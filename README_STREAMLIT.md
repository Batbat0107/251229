# 智谱清言 Streamlit 聊天机器人

基于智谱清言 API 的 Web 聊天机器人，支持人格设定和基石记忆功能。

## 🌟 功能特点

- ✅ **Web 界面**：美观的 Streamlit 界面
- ✅ **多轮对话**：保持上下文，支持连续对话
- ✅ **人格设定**：支持切换不同的人格
- ✅ **基石记忆**：基于《西部世界》风格的 cornerstone 记忆系统
- ✅ **对话管理**：清空历史、查看统计等功能

## 🚀 快速开始

### 本地运行

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **运行应用**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **访问应用**
   - 浏览器会自动打开 `http://localhost:8501`
   - 或手动访问该地址

### 部署到 Streamlit Cloud

详细步骤请参考 [Streamlit部署指南.md](./Streamlit部署指南.md)

## 📁 项目结构

```
.
├── streamlit_app.py          # Streamlit 主应用
├── chatbot.py                # 核心聊天逻辑
├── life.json                 # 基石记忆文件
├── requirements.txt          # 依赖列表
├── .streamlit/
│   └── config.toml          # Streamlit 配置
└── README_STREAMLIT.md       # 本文档
```

## 🎨 使用界面

### 主界面
- **聊天区域**：显示对话历史
- **输入框**：在底部输入消息

### 侧边栏
- **人格设定**：选择不同的人格
- **基石记忆**：查看已加载的基石记忆
- **对话管理**：清空对话历史
- **统计信息**：查看对话统计

## ⚙️ 配置

### API 配置

API 密钥配置在 `chatbot.py` 中，或通过 Streamlit Secrets 设置：

```toml
[api]
key = "your-api-key"
url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
model = "glm-4"
```

### 人格设定

在 `chatbot.py` 的 `PERSONALITIES` 字典中添加新的人格。

### 基石记忆

编辑 `life.json` 文件添加或修改基石记忆。

## 🔧 开发

### 修改界面

编辑 `streamlit_app.py` 来修改界面布局和功能。

### 添加功能

核心逻辑在 `chatbot.py` 中，可以扩展：
- 新的 API 功能
- 新的对话管理功能
- 新的人格设定

## 📝 注意事项

1. **API 密钥安全**：不要将 API 密钥提交到公开仓库
2. **对话历史**：刷新页面后对话历史会重置（这是 Streamlit 的正常行为）
3. **性能**：大量对话历史可能影响响应速度

## 📄 许可证

本项目仅供学习和个人使用。

## 🙏 致谢

- 智谱清言 API
- Streamlit 框架

