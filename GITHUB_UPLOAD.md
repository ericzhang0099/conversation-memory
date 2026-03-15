# GitHub 上传指南

## 方案1: 使用 SSH 推送（推荐）

### 1. 确保SSH密钥已配置

```bash
# 查看公钥
cat ~/.ssh/id_ed25519_github.pub

# 复制内容添加到 GitHub
# 访问: https://github.com/settings/keys
# 点击 "New SSH key"
```

### 2. 在GitHub创建空仓库

访问: https://github.com/new
- 仓库名: `conversation-memory`
- 描述: `对话记忆系统 - 三种记忆胶囊（关键词/事件/工具）`
- 选择 "Public" 或 "Private"
- 不要勾选 "Add a README"
- 点击 "Create repository"

### 3. 推送代码

```bash
cd /root/.openclaw/workspace/skills/conversation-memory

# 添加远程仓库
git remote add origin git@github.com:ericzhang/conversation-memory.git

# 推送代码
git push -u origin main
```

## 方案2: 使用 HTTPS 推送

```bash
# 添加远程仓库（使用HTTPS）
git remote add origin https://github.com/ericzhang/conversation-memory.git

# 推送（需要输入GitHub用户名和密码/Token）
git push -u origin main
```

## 方案3: 使用 GitHub CLI (gh)

```bash
# 安装gh
# Mac: brew install gh
# Linux: 见 https://github.com/cli/cli#installation

# 登录
git auth login

# 创建仓库并推送
cd /root/.openclaw/workspace/skills/conversation-memory
git create ericzhang/conversation-memory --public
git push -u origin main
```

## 📦 创建 Release

推送完成后：

1. 访问: https://github.com/ericzhang/conversation-memory/releases
2. 点击 "Create a new release"
3. 填写信息：
   - Tag: `v1.0.0`
   - Title: `对话记忆系统 v1.0.0`
   - Description:
     ```
     ## 对话记忆系统 v1.0.0

     ### 三种记忆胶囊
     - 🔑 关键词胶囊: 自动提取高频词、频次排序、次日追问
     - 💊 事件胶囊: 目的→方法→结果→影响、1/2/3/7天回顾
     - 🔧 工具胶囊: 情景→工具→工作流、效率评估、模板复用

     ### 使用
     ```bash
     # 初始化
     python3 scripts/conversation_memory.py init
     
     # 每日启动
     ./scripts/daily_start.sh
     ```
     ```
4. 上传 `conversation-memory.skill` 文件
5. 点击 "Publish release"

## 🔗 相关链接

- 仓库地址: https://github.com/ericzhang/conversation-memory
- 文档: https://github.com/ericzhang/conversation-memory/blob/main/README.md

## ⚠️ 注意事项

1. 确保有GitHub账号的写入权限
2. SSH密钥需要添加到GitHub账户
3. 如果使用HTTPS，需要生成Personal Access Token代替密码