#!/bin/bash

echo "=========================================="
echo "启动 GLM-OCR Web服务"
echo "=========================================="

# 检查是否已部署
if [ ! -d "venv" ]; then
    echo "❌ 错误: 未找到虚拟环境，请先运行 ./deploy.sh"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查端口是否被占用
if lsof -i:8080 > /dev/null 2>&1; then
    echo "⚠️  端口8080已被占用，正在停止旧服务..."
    lsof -ti:8080 | xargs kill -9 2>/dev/null
    sleep 2
fi

if lsof -i:8000 > /dev/null 2>&1; then
    echo "⚠️  端口8000已被占用，正在停止旧服务..."
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    sleep 2
fi

# 启动MLX服务
echo ""
echo "🚀 启动MLX推理服务..."
export HF_ENDPOINT=https://hf-mirror.com
nohup mlx_vlm.server --trust-remote-code --port 8080 > mlx_server.log 2>&1 &
MLX_PID=$!
echo "   ✓ MLX服务已启动 (PID: $MLX_PID)"

# 等待MLX服务就绪
echo ""
echo "⏳ 等待MLX服务就绪..."
sleep 5

# 启动Web服务
echo ""
echo "🚀 启动Web服务..."
nohup python app.py > web_server.log 2>&1 &
WEB_PID=$!
echo "   ✓ Web服务已启动 (PID: $WEB_PID)"

echo ""
echo "=========================================="
echo "✅ 服务启动成功！"
echo "=========================================="
echo ""
echo "📖 访问地址："
echo "   Web界面: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "📋 服务信息："
echo "   MLX服务PID: $MLX_PID"
echo "   Web服务PID: $WEB_PID"
echo ""
echo "📝 日志文件："
echo "   MLX日志: mlx_server.log"
echo "   Web日志: web_server.log"
echo ""
echo "🛑 停止服务: ./stop.sh"
echo ""
