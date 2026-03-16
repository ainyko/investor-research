# 安全提交指南

## 敏感信息检测

本项目已配置 pre-commit hook，自动检测以下敏感信息：
- AWS Access Key (`AKIA...`)
- GitHub Token (`ghp_...`)
- OpenAI API Key (`sk-...`)
- Slack Token (`xox...`)
- Stripe Key (`sk_live_...`)
- 通用 Token (32位以上十六进制字符串)
- 密码/密钥 (password=/secret=/api_key= 后面跟8位以上字符)

## 配置 Token

### 方式 1: 环境变量（推荐）
```bash
# 复制模板
cp config/.env.example config/.env

# 编辑填入真实 Token
nano config/.env
```

### 方式 2: 程序运行时传入
```python
import os
os.environ["TUSHARE_TOKEN"] = "your_token"
```

## 禁止提交的内容

以下文件**永远不要**提交到 Git：
- `.env` (包含真实 Token)
- `*.pem`, `*.key` (私钥)
- `secrets/`, `credentials/` (凭证目录)
- 任何包含真实 API Token 的文件

## 快速检查

提交前自动运行检查，如需手动检查：
```bash
git diff --cached | grep -E "[a-f0-9]{32,}"
```
