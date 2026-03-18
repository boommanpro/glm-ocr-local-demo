#!/bin/bash

set -e

echo "=========================================="
echo "GLM-OCR Web服务 一键部署脚本"
echo "=========================================="
echo ""

# 检查Python版本
echo "📋 检查Python版本..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Python版本: $PYTHON_VERSION"

# 检查是否为Apple Silicon
echo ""
echo "📋 检查系统架构..."
ARCH=$(uname -m)
if [ "$ARCH" != "arm64" ]; then
    echo "❌ 错误: 此项目仅支持Apple Silicon Mac (M系列芯片)"
    echo "   当前架构: $ARCH"
    exit 1
fi
echo "   ✓ Apple Silicon Mac (arm64)"

# 创建虚拟环境
echo ""
echo "📦 创建Python虚拟环境..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "   ✓ 虚拟环境创建成功"
else
    echo "   ✓ 虚拟环境已存在"
fi

# 激活虚拟环境
echo ""
echo "🔧 激活虚拟环境..."
source venv/bin/activate
echo "   ✓ 虚拟环境已激活"

# 升级pip
echo ""
echo "📦 升级pip..."
pip install --upgrade pip -q
echo "   ✓ pip已升级"

# 安装依赖
echo ""
echo "📦 安装项目依赖..."
pip install -r requirements.txt -q
echo "   ✓ 依赖安装完成"

# 检查模型是否已下载
echo ""
echo "📥 检查GLM-OCR模型..."
MODEL_CACHE="$HOME/.cache/huggingface/hub/models--mlx-community--GLM-OCR-bf16"
if [ -d "$MODEL_CACHE" ]; then
    echo "   ✓ 模型已存在"
else
    echo "   ⚠️  模型未下载，首次启动时将自动下载（约2.2GB）"
    echo "   使用Hugging Face镜像加速下载..."
    export HF_ENDPOINT=https://hf-mirror.com
fi

echo ""
echo "=========================================="
echo "✅ 部署完成！"
echo "=========================================="
echo ""
echo "🚀 启动服务："
echo ""
echo "方法一：手动启动（推荐用于调试）"
echo ""
echo "  终端1 - 启动MLX服务:"
echo "    source venv/bin/activate"
echo "    export HF_ENDPOINT=https://hf-mirror.com"
echo "    mlx_vlm.server --trust-remote-code --port 8080"
echo ""
echo "  终端2 - 启动Web服务:"
echo "    source venv/bin/activate"
echo "    python app.py"
echo ""
echo "方法二：后台启动"
echo ""
echo "  启动MLX服务:"
echo "    nohup bash -c 'source venv/bin/activate && export HF_ENDPOINT=https://hf-mirror.com && mlx_vlm.server --trust-remote-code --port 8080' > mlx_server.log 2>&1 &"
echo ""
echo "  启动Web服务:"
echo "    nohup bash -c 'source venv/bin/activate && python app.py' > web_server.log 2>&1 &"
echo ""
echo "📖 访问服务："
echo "   Web界面: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "🛑 停止服务："
echo "   pkill -f 'mlx_vlm.server'"
echo "   pkill -f 'python app.py'"
echo ""
