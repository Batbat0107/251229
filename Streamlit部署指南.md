# Streamlit 部署指南

本指南将帮助你将智谱清言聊天机器人部署到 Streamlit Cloud。

## 📋 部署前准备

### 1. 确保项目文件完整

确保以下文件存在：
- ✅ `streamlit_app.py` - Streamlit 主应用文件
- ✅ `chatbot.py` - 核心聊天逻辑
- ✅ `life.json` - 基石记忆文件（可选，但推荐）
- ✅ `requirements.txt` - 依赖包列表
- ✅ `.streamlit/config.toml` - Streamlit 配置（可选）

### 2. 检查 requirements.txt

确保 `requirements.txt` 包含：
```
requests>=2.32.0
streamlit>=1.28.0
```

### 3. 准备 Git 仓库

如果还没有 Git 仓库，需要先初始化：

```bash
# 初始化 Git 仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: Streamlit chatbot app"
```

## 🚀 部署到 Streamlit Cloud

### 方法一：通过 Streamlit Cloud 网站部署（推荐）

1. **访问 Streamlit Cloud**
   - 打开 https://share.streamlit.io/
   - 使用 GitHub 账号登录

2. **连接 GitHub 仓库**
   - 点击 "New app"
   - 选择你的 GitHub 仓库
   - 选择分支（通常是 `main` 或 `master`）

3. **配置应用**
   - **Main file path**: 输入 `streamlit_app.py`
   - **Python version**: 选择 3.9 或更高版本（推荐 3.11）
   - 点击 "Deploy!"

4. **等待部署**
   - Streamlit Cloud 会自动安装依赖并启动应用
   - 通常需要 1-3 分钟

5. **访问应用**
   - 部署成功后，你会得到一个公开的 URL
   - 例如：`https://your-app-name.streamlit.app`

### 方法二：通过 GitHub Actions 自动部署

如果你使用 GitHub Actions，Streamlit Cloud 会在你推送代码时自动重新部署。

## 🔐 配置 API 密钥（重要）

### 方式一：使用 Streamlit Secrets（推荐）

1. **在 Streamlit Cloud 中设置 Secrets**
   - 进入你的应用页面
   - 点击右上角的 "⋮" 菜单
   - 选择 "Settings" → "Secrets"
   - 添加以下内容：

```toml
[api]
key = "8aa07b3f4eb144c9a26008ca25708831.gBMBBgJE8LdafhtC"
url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
model = "glm-4"
```

2. **修改代码以使用 Secrets**

如果使用 secrets，需要修改 `chatbot.py`：

```python
import streamlit as st

# 从 secrets 读取 API 配置（如果存在）
if hasattr(st, 'secrets') and 'api' in st.secrets:
    API_KEY = st.secrets['api']['key']
    API_URL = st.secrets['api']['url']
    MODEL = st.secrets['api']['model']
else:
    # 回退到硬编码的值（仅用于本地开发）
    API_KEY = '8aa07b3f4eb144c9a26008ca25708831.gBMBBgJE8LdafhtC'
    API_URL = 'https://open.bigmodel.cn/api/paas/v4/chat/completions'
    MODEL = 'glm-4'
```

### 方式二：使用环境变量

在 Streamlit Cloud 的 Settings 中设置环境变量：
- `API_KEY`: 你的 API 密钥
- `API_URL`: API 端点
- `MODEL`: 模型名称

## 📁 文件结构要求

Streamlit Cloud 需要以下结构：

```
your-repo/
├── streamlit_app.py      # 主应用文件（必需）
├── chatbot.py            # 核心逻辑
├── life.json             # 基石记忆（可选）
├── requirements.txt      # 依赖列表（必需）
├── .streamlit/
│   └── config.toml       # 配置（可选）
└── README.md             # 说明文档（推荐）
```

## 🧪 本地测试

在部署前，建议先在本地测试：

```bash
# 激活虚拟环境
.\venv\Scripts\Activate.ps1

# 安装 streamlit（如果还没安装）
pip install streamlit

# 运行应用
streamlit run streamlit_app.py
```

应用会在 `http://localhost:8501` 启动。

## ⚠️ 常见问题

### 1. 部署失败：找不到模块

**问题**：`ModuleNotFoundError: No module named 'xxx'`

**解决**：
- 检查 `requirements.txt` 是否包含所有依赖
- 确保依赖版本兼容

### 2. API 密钥错误

**问题**：API 调用返回 401 错误

**解决**：
- 检查 Streamlit Secrets 中的 API 密钥是否正确
- 确保密钥格式正确，没有多余空格

### 3. 找不到 life.json

**问题**：应用运行但提示未找到 life.json

**解决**：
- 确保 `life.json` 已提交到 Git 仓库
- 检查文件路径是否正确

### 4. 对话历史不持久

**问题**：刷新页面后对话历史丢失

**解决**：
- 这是正常行为，Streamlit 的 session state 在刷新后会重置
- 如果需要持久化，可以考虑使用数据库或文件存储

## 🔄 更新应用

每次更新代码后：

1. **提交到 Git**
   ```bash
   git add .
   git commit -m "Update: 描述你的更改"
   git push
   ```

2. **Streamlit Cloud 自动部署**
   - 推送后，Streamlit Cloud 会自动检测更改
   - 通常在 1-2 分钟内完成重新部署

## 📊 监控和日志

- **查看日志**：在 Streamlit Cloud 应用页面点击 "Manage app" → "Logs"
- **查看统计**：Streamlit Cloud 提供基本的访问统计

## 🔒 安全建议

1. **不要提交 API 密钥到 Git**
   - 使用 `.gitignore` 排除敏感文件
   - 使用 Streamlit Secrets 管理密钥

2. **限制访问（可选）**
   - Streamlit Cloud 免费版是公开的
   - 如果需要私有部署，考虑使用其他平台

3. **API 使用限制**
   - 注意 API 调用次数限制
   - 考虑添加速率限制

## 📝 下一步

部署成功后，你可以：
- 分享应用链接给朋友使用
- 继续开发新功能
- 添加更多人格设定
- 优化用户体验

## 🆘 获取帮助

如果遇到问题：
1. 查看 Streamlit Cloud 的日志
2. 检查 GitHub Issues
3. 参考 Streamlit 官方文档：https://docs.streamlit.io/

---

**祝你部署顺利！** 🎉

