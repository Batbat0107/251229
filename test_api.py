#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试智谱清言 API 连接
"""

import requests
import json

API_KEY = '8aa07b3f4eb144c9a26008ca25708831.gBMBBgJE8LdafhtC'

# 尝试不同的 API 端点
API_ENDPOINTS = [
    {
        'url': 'https://open.bigmodel.cn/api/paas/v4/chat/completions',
        'model': 'glm-4',
        'name': '智谱清言 v4'
    },
    {
        'url': 'https://api.chatglm.cn/v1/chat/completions',
        'model': 'chatglm-4',
        'name': 'ChatGLM v1'
    }
]

def test_api(endpoint_info):
    """测试 API 端点"""
    print(f"\n测试 {endpoint_info['name']}...")
    print(f"URL: {endpoint_info['url']}")
    print(f"模型: {endpoint_info['model']}")
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': endpoint_info['model'],
        'messages': [
            {'role': 'user', 'content': '你好'}
        ]
    }
    
    try:
        response = requests.post(endpoint_info['url'], headers=headers, json=data, timeout=10)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✓ 连接成功！")
            if 'choices' in result:
                print(f"回复: {result['choices'][0]['message']['content'][:50]}...")
            return True
        else:
            print(f"✗ 连接失败")
            print(f"响应: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"✗ 错误: {str(e)}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("智谱清言 API 连接测试")
    print("=" * 60)
    
    success = False
    for endpoint in API_ENDPOINTS:
        if test_api(endpoint):
            success = True
            print(f"\n✓ 推荐使用此端点配置")
            print(f"  API_URL = '{endpoint['url']}'")
            print(f"  MODEL = '{endpoint['model']}'")
            break
    
    if not success:
        print("\n⚠ 所有端点测试失败，请检查：")
        print("  1. API 密钥是否正确")
        print("  2. 网络连接是否正常")
        print("  3. API 端点地址是否有更新")



