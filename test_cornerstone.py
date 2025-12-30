#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 Cornerstone 记忆加载功能
"""

import json
import os

def load_life_memory():
    """测试加载 life.json"""
    try:
        path = 'life.json'
        if not os.path.exists(path):
            return None

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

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
            
            return memory_text
        else:
            return json.dumps(data, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"错误: {e}"

if __name__ == '__main__':
    print("=" * 60)
    print("Cornerstone 记忆加载测试")
    print("=" * 60)
    print()
    
    result = load_life_memory()
    if result:
        print(result)
        print("=" * 60)
        print("Cornerstone 记忆加载成功！")
    else:
        print("未找到 life.json 或加载失败")

