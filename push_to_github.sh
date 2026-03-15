#!/bin/bash
# GitHub 上传脚本
# 使用前需要确保有GitHub访问权限

echo "🚀 准备上传对话记忆系统到 GitHub"
echo "================================"

# 配置信息
REPO_NAME="conversation-memory"
GITHUB_USER="ericzhang"

echo ""
echo "步骤1: 添加远程仓库"
git remote add origin "git@github.com:${GITHUB_USER}/${REPO_NAME}.git" 2>/dev/null || \
git remote set-url origin "git@github.com:${GITHUB_USER}/${REPO_NAME}.git"

echo ""
echo "步骤2: 确保SSH密钥已添加到GitHub"
echo "SSH公钥:"
cat ~/.ssh/id_ed25519_github.pub 2>/dev/null || cat ~/.ssh/id_rsa.pub 2>/dev/null || echo "未找到SSH密钥"

echo ""
echo "步骤3: 测试GitHub连接"
ssh -T git@github.com

echo ""
echo "步骤4: 推送代码"
git push -u origin main

echo ""
echo "================================"
echo "✅ 上传完成!"
echo ""
echo "访问地址: https://github.com/${GITHUB_USER}/${REPO_NAME}"

# 创建Release的说明
cat << 'EOF'

📦 创建Release步骤:
1. 访问 https://github.com/ericzhang/conversation-memory/releases
2. 点击 "Create a new release"
3. 版本号: v1.0.0
4. 标题: 对话记忆系统 v1.0.0
5. 上传文件: conversation-memory.skill
6. 点击 "Publish release"

EOF