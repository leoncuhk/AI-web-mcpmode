#!/bin/bash
# BTC 挖矿投资计算器 - 启动/重启脚本

set -e

PROJECT_ROOT="/root/AI-web-mcpmode"
BACKEND_DIR="${PROJECT_ROOT}/backend"
FRONTEND_DIR="${PROJECT_ROOT}/frontend"

echo "========================================="
echo "  BTC 挖矿投资计算器"
echo "========================================="

# 停止旧服务
echo "[1/5] 停止旧服务..."
pkill -9 -f "uvicorn main:app" 2>/dev/null || true
pkill -9 -f "python3 -m http.server 3000" 2>/dev/null || true
sleep 1

# 检查目录
if [ ! -d "$BACKEND_DIR" ] || [ ! -d "$FRONTEND_DIR" ]; then
    echo "错误：目录不存在"
    exit 1
fi

# 添加缓存清理提示
echo "[2/5] 清理浏览器缓存提示..."
echo "  ⚠️  如果页面不更新，请清理浏览器缓存："
echo "     电脑端: Ctrl+F5 或 Ctrl+Shift+R"
echo "     手机端: 清除浏览器缓存后重新访问"

# 启动后端
echo "[3/5] 启动后端 (8003)..."
cd "$BACKEND_DIR"
nohup uvicorn main:app --host 0.0.0.0 --port 8003 > backend.log 2>&1 &
BACKEND_PID=$!
echo "  后端 PID: $BACKEND_PID"
sleep 5

# 启动前端
echo "[4/5] 启动前端 (3000)..."
cd "$FRONTEND_DIR"
nohup python3 -m http.server 3000 > frontend.log 2>&1 &
FRONTEND_PID=$!
echo "  前端 PID: $FRONTEND_PID"
sleep 2

# 验证
echo "[5/5] 验证服务..."
if ss -tlnp 2>/dev/null | grep -q ":8003" && ss -tlnp 2>/dev/null | grep -q ":3000"; then
    echo "✓ 后端运行中 (8003)"
    echo "✓ 前端运行中 (3000)"
elif netstat -tlnp 2>/dev/null | grep -q ":8003" && netstat -tlnp 2>/dev/null | grep -q ":3000"; then
    echo "✓ 后端运行中 (8003)"
    echo "✓ 前端运行中 (3000)"
else
    echo "⚠ 服务状态异常"
fi

echo ""
echo "========================================="
echo "✓ 启动完成"
echo "========================================="
echo "访问: http://118.145.176.140:3000"
echo ""
echo "📱 首次访问或更新后请："
echo "   电脑: Ctrl+F5 强制刷新"
echo "   手机: 清除浏览器缓存"
echo ""
echo "日志: tail -f backend/backend.log"
echo "停止: bash stop.sh"
echo "========================================="
