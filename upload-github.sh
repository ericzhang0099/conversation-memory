#!/bin/bash
# GitHub一键上传脚本
# 使用前请确保已配置GitHub访问权限

echo "🚀 GitHub上传向导"
echo "=================="
echo ""

# 配置
GITHUB_USER="ericzhang"
REPO_NAME="conversation-memory"
REPO_URL="https://github.com/${GITHUB_USER}/${REPO_NAME}"

echo "📋 步骤1: 检查GitHub访问"
echo "------------------------"

# 检查是否有SSH密钥
if [ -f ~/.ssh/id_ed25519_github.pub ] || [ -f ~/.ssh/id_rsa.pub ]; then
    echo "✅ 找到SSH公钥"
    echo ""
    echo "请确保已将公钥添加到GitHub:"
    cat ~/.ssh/id_ed25519_github.pub 2>/dev/null || cat ~/.ssh/id_rsa.pub 2>/dev/null
    echo ""
    echo "添加地址: https://github.com/settings/keys"
    echo ""
    USE_SSH=true
else
    echo "⚠️ 未找到SSH密钥，将使用HTTPS方式"
    echo "推送时需要输入GitHub用户名和个人访问令牌(PAT)"
    echo ""
    USE_SSH=false
fi

echo ""
echo "📋 步骤2: 配置远程仓库"
echo "----------------------"

cd /root/.openclaw/workspace/skills/conversation-memory

if [ "$USE_SSH" = true ]; then
    git remote set-url origin "git@github.com:${GITHUB_USER}/${REPO_NAME}.git"
    echo "✅ 已配置SSH远程仓库"
else
    git remote set-url origin "https://github.com/${GITHUB_USER}/${REPO_NAME}.git"
    echo "✅ 已配置HTTPS远程仓库"
fi

echo ""
echo "📋 步骤3: 推送到GitHub"
echo "----------------------"
echo "执行: git push -u origin main"
echo ""

if [ "$USE_SSH" = true ]; then
    # 测试SSH连接
    echo "测试SSH连接..."
    ssh -T git@github.com 2>&1
    echo ""
fi

# 执行推送
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 推送成功！"
    echo ""
    echo "仓库地址: ${REPO_URL}"
    echo ""
    echo "📦 接下来创建Release:"
    echo "1. 访问: ${REPO_URL}/releases"
    echo "2. 点击 'Create a new release'"
    echo "3. Tag: v1.0.0"
    echo "4. 上传文件: conversation-memory.skill"
    echo "5. 点击 'Publish release'"
else
    echo ""
    echo "❌ 推送失败"
    echo ""
    echo "可能的解决方案:"
    echo "1. 确认GitHub仓库已创建: https://github.com/new"
    echo "2. 确认有推送权限"
    echo "3. 如使用HTTPS，确保输入正确的用户名和PAT"
fi