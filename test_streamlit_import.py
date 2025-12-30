#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试 Streamlit 应用所需的导入"""

try:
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
    print("所有导入成功！")
    print(f"可用人格: {list(PERSONALITIES.keys())}")
except ImportError as e:
    print(f"导入失败: {e}")

