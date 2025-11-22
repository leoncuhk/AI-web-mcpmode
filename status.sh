#!/bin/bash
# BTC 挖矿投资计算器 - 状态查看

echo "========================================="
echo "  BTC 挖矿投资计算器 - 服务状态"
echo "========================================="

# 检查进程
BACKEND_PIDS=$(pgrep -f "uvicorn main:app" || true)
FRONTEND_PIDS=$(pgrep -f "python3 -m http.server 3000" || true)

if [ -n "$BACKEND_PIDS" ]; then
    echo "✓ 后端运行中: PID $BACKEND_PIDS"
else
    echo "✗ 后端未运行"
fi

if [ -n "$FRONTEND_PIDS" ]; then
    echo "✓ 前端运行中: PID $FRONTEND_PIDS"
else
    echo "✗ 前端未运行"
fi

# 检查端口
echo ""
echo "端口监听:"
if command -v ss &> /dev/null; then
    ss -tlnp 2>/dev/null | grep -E ":(3000|8003)" || echo "  无端口监听"
elif command -v netstat &> /dev/null; then
    netstat -tlnp 2>/dev/null | grep -E ":(3000|8003)" || echo "  无端口监听"
fi

echo ""
echo "========================================="
echo "访问: http://118.145.176.140:3000"
echo "日志: tail -f backend/backend.log"
echo "========================================="

