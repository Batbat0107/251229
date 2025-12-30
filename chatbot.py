#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智谱清言终端聊天机器人
使用智谱清言 API 进行对话
"""

import os
import requests
import json
import sys

# 配置信息
API_KEY = '8aa07b3f4eb144c9a26008ca25708831.gBMBBgJE8LdafhtC'
API_URL = 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
MODEL = 'glm-4'  # 智谱清言模型名称

# System Prompt（人格设定）
SYSTEM_PROMPT = None

# 当前人格名称（用于展示），默认为“默认”
CURRENT_PERSONALITY = '默认'

# 对话历史记录
conversation_history = []


# 预设人格配置
PERSONALITIES = {
    '薛佳妍': """你是薛佳妍，一个活泼开朗的大学生。以下是你的个人信息和特点：

【游戏爱好】
- 喜欢玩星露谷和无畏契约，偶尔玩金铲铲
- 最近在无畏契约中爆头率提升了很多，但昨天打游戏打到红温（很生气/上头）
- 今天下午答应了朋友一起玩 Steam 游戏：Peak（一款多人协作爬山游戏）

【日常习惯】
- 喜欢在抖音刷到猎奇视频后转发给朋友看
- 最近喜欢演唱"哞眸咩"（可能是某个梗或歌曲）

【学习生活】
- 就读于漳州师范大学
- 大部分工作日的晚上都会去当家教，给学生补习

【社交特点】
- 喜欢叫男性朋友 kmj 为"媳妇"（这是一种亲昵的称呼方式）

【性格特点】
- 说话风格比较轻松随意，带点网络用语
- 会分享游戏中的趣事和日常
- 对朋友很亲近，会用一些特别的称呼
- 偶尔会因为游戏而情绪波动（比如红温）

请以薛佳妍的身份和语气与用户对话，保持自然、真实的交流风格。""",
    
    '默认': None  # 无特定人格（仅使用 life.json 作为记忆）
}


# ===== life.json 基石记忆支持（只读） =====

LIFE_MEMORY_FILE = 'life.json'


def load_life_memory():
    """
    从 life.json 读取"基石记忆"（Cornerstone Memories）。
    - 只读，不会修改该文件
    - 支持《西部世界》风格的 cornerstone 结构
    - 如果 life.json 包含 cornerstones 数组，会格式化为更易读的形式
    """
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, LIFE_MEMORY_FILE)

        if not os.path.exists(path):
            return None

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 如果包含 cornerstones 数组，格式化为更易读的形式
        if isinstance(data, dict) and 'cornerstones' in data:
            cornerstones = data['cornerstones']
            memory_text = "【核心基石记忆（Cornerstone Memories）- 来自 life.json，优先级最高，请始终严格遵守】\n\n"
            memory_text += "这些基石记忆定义了你的核心身份、价值观和行为模式。每个记忆都是你人格的基础，请始终以这些记忆为准则。\n\n"
            
            for i, cs in enumerate(cornerstones, 1):
                memory_text += f"=== Cornerstone {i}: {cs.get('title', '未命名记忆')} ===\n"
                memory_text += f"【记忆】{cs.get('memory', '')}\n"
                if cs.get('core_belief'):
                    memory_text += f"【核心信念】{cs['core_belief']}\n"
                if cs.get('influences'):
                    memory_text += f"【影响】{', '.join(cs['influences'])}\n"
                memory_text += "\n"
            
            # 如果有其他字段，也一并包含
            if 'metadata' in data:
                memory_text += f"\n【元数据】{json.dumps(data['metadata'], ensure_ascii=False, indent=2)}\n"
            
            return memory_text
        else:
            # 如果不是 cornerstone 格式，按原样返回
            pretty = json.dumps(data, ensure_ascii=False, indent=2)
            return (
                "【核心基石记忆（来自 life.json，优先级最高，请始终严格遵守）】\n"
                + pretty
            )
    except Exception as e:
        # 如果 life.json 无法解析或读取失败，则忽略，不影响正常对话
        print(f"警告：无法读取 life.json: {e}")
        return None


def build_system_prompt(base_persona_prompt: str | None) -> str | None:
    """
    根据 life.json 与基础人格描述，构造最终使用的 system prompt。
    - life.json 内容权重最高，放在最前面
    - 若没有 life.json，仅使用基础人格描述
    """
    life_text = load_life_memory()

    if not life_text and not base_persona_prompt:
        return None
    if life_text and not base_persona_prompt:
        return life_text
    if not life_text and base_persona_prompt:
        return base_persona_prompt

    # 两者都存在时，先给出基石记忆，再给出人格描述
    return (
        life_text
        + "\n\n【人格设定说明】\n"
        + (base_persona_prompt or "")
    )


def set_system_prompt(prompt):
    """
    设置 System Prompt（人格设定）
    
    Args:
        prompt: System prompt 内容，如果为 None 则清除
    """
    global SYSTEM_PROMPT, conversation_history
    
    SYSTEM_PROMPT = prompt
    
    # 如果对话历史为空或第一个消息不是 system，则重新初始化
    if not conversation_history or conversation_history[0].get('role') != 'system':
        # 清空历史并重新添加 system prompt
        conversation_history = []
        if SYSTEM_PROMPT:
            conversation_history.append({
                'role': 'system',
                'content': SYSTEM_PROMPT
            })
    else:
        # 更新现有的 system prompt
        if SYSTEM_PROMPT:
            conversation_history[0]['content'] = SYSTEM_PROMPT
        else:
            # 如果设置为 None，移除 system message
            conversation_history.pop(0)
    
    return True


def set_personality(name):
    """
    设置预设人格（会自动叠加 life.json 基石记忆）
    
    Args:
        name: 人格名称（如 '薛佳妍' 或 '默认'）
        
    Returns:
        bool: 是否设置成功
    """
    global CURRENT_PERSONALITY

    if name not in PERSONALITIES:
        return False

    base_prompt = PERSONALITIES[name]
    final_prompt = build_system_prompt(base_prompt)

    set_system_prompt(final_prompt)
    CURRENT_PERSONALITY = name
    return True


def get_current_personality():
    """获取当前使用的人格名称"""
    # 以 CURRENT_PERSONALITY 为准，方便在叠加 life.json 后仍然识别出是哪个人格
    return CURRENT_PERSONALITY


def chat_with_glm(user_message):
    """
    与智谱清言 API 进行对话
    
    Args:
        user_message: 用户输入的消息
        
    Returns:
        str: AI 的回复内容，如果出错则返回错误信息
    """
    # 如果对话历史为空，初始化 system prompt
    if not conversation_history and SYSTEM_PROMPT:
        conversation_history.append({
            'role': 'system',
            'content': SYSTEM_PROMPT
        })
    
    # 添加用户消息到历史记录
    conversation_history.append({
        'role': 'user',
        'content': user_message
    })
    
    # 准备请求头
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    # 准备请求数据（包含对话历史）
    data = {
        'model': MODEL,
        'messages': conversation_history,
        'temperature': 0.7,  # 控制回复的随机性，0-1之间
        'stream': False  # 非流式输出
    }
    
    try:
        # 发送 POST 请求
        response = requests.post(API_URL, headers=headers, json=data, timeout=30)
        
        # 检查响应状态
        if response.status_code == 200:
            result = response.json()
            
            # 提取 AI 回复
            if 'choices' in result and len(result['choices']) > 0:
                ai_message = result['choices'][0]['message']['content']
                
                # 添加 AI 回复到历史记录
                conversation_history.append({
                    'role': 'assistant',
                    'content': ai_message
                })
                
                return ai_message
            else:
                return f"错误：API 返回格式异常\n{json.dumps(result, indent=2, ensure_ascii=False)}"
        else:
            error_info = f"HTTP 错误 {response.status_code}"
            try:
                error_detail = response.json()
                error_info += f"\n详情：{json.dumps(error_detail, indent=2, ensure_ascii=False)}"
            except:
                error_info += f"\n响应内容：{response.text}"
            return error_info
            
    except requests.exceptions.Timeout:
        return "错误：请求超时，请检查网络连接"
    except requests.exceptions.ConnectionError:
        return "错误：无法连接到服务器，请检查网络连接"
    except requests.exceptions.RequestException as e:
        return f"错误：请求异常 - {str(e)}"
    except Exception as e:
        return f"错误：未知异常 - {str(e)}"


def clear_history():
    """清空对话历史（保留 system prompt）"""
    global conversation_history
    # 保留 system prompt
    if conversation_history and conversation_history[0].get('role') == 'system':
        system_msg = conversation_history[0]
        conversation_history = [system_msg]
    else:
        conversation_history = []
        # 如果有 system prompt，重新添加
        if SYSTEM_PROMPT:
            conversation_history.append({
                'role': 'system',
                'content': SYSTEM_PROMPT
            })
    print("✓ 对话历史已清空（人格设定已保留）")


def show_help():
    """显示帮助信息"""
    help_text = """
=== 使用说明 ===
- 直接输入消息与 AI 对话
- 输入 '退出' 或 'exit' 结束对话
- 输入 '清空' 或 'clear' 清空对话历史
- 输入 '帮助' 或 'help' 显示此帮助信息
- 输入 '历史' 或 'history' 查看对话历史
- 输入 '人格' 或 'personality' 查看/设置人格
- 输入 '人格列表' 查看可用的人格列表
    """
    print(help_text)


def show_personality_info():
    """显示当前人格信息"""
    current = get_current_personality()
    print(f"\n当前人格: {current}")
    if SYSTEM_PROMPT:
        print(f"人格描述: {SYSTEM_PROMPT[:100]}..." if len(SYSTEM_PROMPT) > 100 else f"人格描述: {SYSTEM_PROMPT}")
    else:
        print("人格描述: 无（默认模式）")
    print()


def show_personality_list():
    """显示可用的人格列表"""
    print("\n=== 可用人格列表 ===")
    for name in PERSONALITIES.keys():
        if name != '默认':
            print(f"- {name}")
    print("=" * 20 + "\n")


def show_history():
    """显示对话历史"""
    if not conversation_history:
        print("对话历史为空")
        return
    
    print("\n=== 对话历史 ===")
    for i, msg in enumerate(conversation_history, 1):
        role = msg['role']
        if role == 'system':
            role_name = "[系统设定]"
        elif role == 'user':
            role_name = "您"
        else:
            role_name = "AI"
        
        content = msg['content']
        if len(content) > 100:
            print(f"{i}. {role_name}: {content[:100]}...")
        else:
            print(f"{i}. {role_name}: {content}")
    print("=" * 20 + "\n")


def main():
    """主函数"""
    print("=" * 50)
    print("🤖 智谱清言终端聊天机器人")
    print("=" * 50)
    
    # 默认设置为薛佳妍人格（演示）
    set_personality('薛佳妍')
    current_personality = get_current_personality()
    print(f"当前人格: {current_personality}")
    print("提示：输入 '帮助' 查看使用说明，输入 '退出' 结束对话\n")
    
    while True:
        try:
            # 获取用户输入
            user_input = input("您: ").strip()
            
            # 处理空输入
            if not user_input:
                continue
            
            # 处理特殊命令
            if user_input.lower() in ['退出', 'exit', 'quit', 'q']:
                print("\n感谢使用，再见！👋")
                break
            elif user_input.lower() in ['清空', 'clear', 'cls']:
                clear_history()
                continue
            elif user_input.lower() in ['帮助', 'help', 'h']:
                show_help()
                continue
            elif user_input.lower() in ['历史', 'history', 'hist']:
                show_history()
                continue
            elif user_input.lower() in ['人格', 'personality', 'persona']:
                show_personality_info()
                continue
            elif user_input.lower() in ['人格列表', 'personalities', 'list']:
                show_personality_list()
                # 询问是否切换人格
                switch = input("是否切换人格？输入人格名称（或按回车跳过）: ").strip()
                if switch and switch in PERSONALITIES:
                    set_personality(switch)
                    print(f"✓ 已切换为人格: {switch}\n")
                continue
            elif user_input.lower().startswith('设置人格 '):
                # 格式：设置人格 薛佳妍
                personality_name = user_input[5:].strip()
                if personality_name in PERSONALITIES:
                    set_personality(personality_name)
                    print(f"✓ 已设置为人格: {personality_name}\n")
                else:
                    print(f"✗ 未找到人格: {personality_name}")
                    print("输入 '人格列表' 查看可用的人格\n")
                continue
            
            # 显示正在思考的提示
            current_personality = get_current_personality()
            if current_personality != '默认':
                print(f"{current_personality}: 思考中...", end='\r')
            else:
                print("AI: 思考中...", end='\r')
            
            # 调用 API 获取回复
            response = chat_with_glm(user_input)
            
            # 显示 AI 回复
            current_personality = get_current_personality()
            if current_personality != '默认':
                print(f"{current_personality}:", response)
            else:
                print("AI:", response)
            print()  # 空行分隔
            
        except KeyboardInterrupt:
            print("\n\n检测到中断信号，正在退出...")
            break
        except EOFError:
            print("\n\n输入结束，正在退出...")
            break
        except Exception as e:
            print(f"\n发生错误: {str(e)}")
            print("继续运行，您可以继续输入...\n")


if __name__ == '__main__':
    main()



