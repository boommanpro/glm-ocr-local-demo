#!/bin/bash

echo "=========================================="
echo "停止 GLM-OCR Web服务"
echo "=========================================="

# 停止MLX服务
echo "🛑 停止MLX推理服务..."
if lsof -i:8080 > /dev/null 2>&1; then
    lsof -ti:8080 | xargs kill -9 2>/dev/null
    echo "   ✓ MLX服务已停止"
else
    echo "   ℹ️  MLX服务未运行"
fi

# 停止Web服务
echo ""
echo "🛑 停止Web服务..."
if lsof -i:8000 > /dev/null 2>&1; then
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    echo "   ✓ Web服务已停止"
else
    echo "   ℹ️  Web服务未运行"
fi

echo ""
echo "=========================================="
echo "✅ 所有服务已停止"
echo "=========================================="
