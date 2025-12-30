#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
智谱清言 Streamlit 聊天机器人
基于 chatbot.py 的 Web 界面版本
"""

import streamlit as st
import os
import json
import requests
from chatbot import (
    PERSONALITIES,
    set_personality,
    get_current_personality,
    chat_with_glm,
    clear_history,
    conversation_history,
    SYSTEM_PROMPT,
    load_life_memory
)

# 页面配置
st.set_page_config(
    page_title="智谱清言聊天机器人",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS
st.markdown("""
<style>
    .stChatMessage {
        padding: 1rem;
    }
    .main-header {
        text-align: center;
        padding: 1rem 0;
        border-bottom: 2px solid #e0e0e0;
        margin-bottom: 2rem;
    }
    .personality-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        background-color: #4CAF50;
        color: white;
        border-radius: 15px;
        font-size: 0.9rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# 初始化 session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'personality_initialized' not in st.session_state:
    st.session_state.personality_initialized = False
if 'current_personality' not in st.session_state:
    st.session_state.current_personality = '默认'


def initialize_personality():
    """初始化人格设定"""
    if not st.session_state.personality_initialized:
        # 默认设置为薛佳妍人格
        set_personality('薛佳妍')
        st.session_state.current_personality = get_current_personality()
        st.session_state.personality_initialized = True


def display_chat_message(role, content):
    """显示聊天消息"""
    with st.chat_message(role):
        st.markdown(content)


def main():
    # 初始化人格
    initialize_personality()
    
    # 主标题
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    st.title("🤖 智谱清言聊天机器人")
    current_persona = get_current_personality()
    if current_persona != '默认':
        st.markdown(f'<span class="personality-badge">当前人格: {current_persona}</span>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 侧边栏
    with st.sidebar:
        st.header("⚙️ 设置")
        
        # 人格选择
        st.subheader("人格设定")
        personality_options = list(PERSONALITIES.keys())
        selected_personality = st.selectbox(
            "选择人格",
            personality_options,
            index=personality_options.index(st.session_state.current_personality) if st.session_state.current_personality in personality_options else 0
        )
        
        if selected_personality != st.session_state.current_personality:
            set_personality(selected_personality)
            st.session_state.current_personality = selected_personality
            # 清空对话历史但保留 system prompt
            st.session_state.messages = []
            st.rerun()
        
        # 显示基石记忆状态
        st.subheader("📚 基石记忆")
        life_memory = load_life_memory()
        if life_memory:
            st.success("✓ 已加载 life.json 基石记忆")
            with st.expander("查看基石记忆"):
                st.text(life_memory[:500] + "..." if len(life_memory) > 500 else life_memory)
        else:
            st.info("未找到 life.json 文件")
        
        # 对话历史管理
        st.subheader("💬 对话管理")
        if st.button("清空对话历史", use_container_width=True):
            clear_history()
            st.session_state.messages = []
            st.rerun()
        
        # 显示对话统计
        st.subheader("📊 统计信息")
        st.metric("对话轮数", len([m for m in st.session_state.messages if m['role'] == 'user']))
        st.metric("总消息数", len(st.session_state.messages))
        
        # 帮助信息
        with st.expander("ℹ️ 使用帮助"):
            st.markdown("""
            **基本功能：**
            - 在下方输入框输入消息与 AI 对话
            - 支持多轮对话，保持上下文
            - 可以切换不同的人格设定
            
            **人格设定：**
            - 选择不同的人格会有不同的对话风格
            - 基石记忆（life.json）会自动加载并应用
            
            **对话管理：**
            - 清空对话历史会保留人格设定
            - 切换人格会自动清空对话历史
            """)
    
    # 显示聊天历史
    for message in st.session_state.messages:
        role_icon = "👤" if message["role"] == "user" else "🤖"
        display_chat_message(message["role"], message["content"])
    
    # 用户输入
    if prompt := st.chat_input("输入你的消息..."):
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_chat_message("user", prompt)
        
        # 获取 AI 回复
        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                response = chat_with_glm(prompt)
                st.markdown(response)
        
        # 添加 AI 回复到消息历史
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    # 底部信息
    st.markdown("---")
    st.caption("💡 提示：基石记忆来自 life.json，具有最高优先级")


if __name__ == "__main__":
    main()

