#!/bin/bash
# BTC挖矿计算器 - 诊断工具

echo "================================"
echo " BTC挖矿计算器 - 系统诊断"
echo "================================"
echo ""

# 1. 检查服务状态
echo "[1] 检查服务状态"
echo "--------------------------------"
if pgrep -f "uvicorn main:app" > /dev/null; then
    BACKEND_PID=$(pgrep -f "uvicorn main:app")
    echo "✓ 后端运行中 (PID: $BACKEND_PID)"
else
    echo "✗ 后端未运行"
fi

if pgrep -f "python3 -m http.server 3000" > /dev/null; then
    FRONTEND_PID=$(pgrep -f "python3 -m http.server 3000")
    echo "✓ 前端运行中 (PID: $FRONTEND_PID)"
else
    echo "✗ 前端未运行"
fi
echo ""

# 2. 检查端口监听
echo "[2] 检查端口监听"
echo "--------------------------------"
if command -v ss &> /dev/null; then
    ss -tlnp 2>/dev/null | grep -E ":(3000|8003)" || echo "无端口监听"
elif command -v netstat &> /dev/null; then
    netstat -tlnp 2>/dev/null | grep -E ":(3000|8003)" || echo "无端口监听"
fi
echo ""

# 3. 测试后端API
echo "[3] 测试后端API"
echo "--------------------------------"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8003/)
if [ "$HTTP_CODE" = "200" ]; then
    echo "✓ 后端API响应正常 (HTTP $HTTP_CODE)"
else
    echo "✗ 后端API响应异常 (HTTP $HTTP_CODE)"
fi

# 测试工具接口
TOOLS_RESPONSE=$(curl -s http://localhost:8003/api/tools)
TOOLS_COUNT=$(echo "$TOOLS_RESPONSE" | python3 -c "import json,sys; data=json.load(sys.stdin); print(data['data']['total_count'])" 2>/dev/null)
if [ ! -z "$TOOLS_COUNT" ]; then
    echo "✓ 工具接口正常 ($TOOLS_COUNT 个工具)"
else
    echo "✗ 工具接口异常"
fi
echo ""

# 4. 测试前端
echo "[4] 测试前端"
echo "--------------------------------"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/)
if [ "$HTTP_CODE" = "200" ]; then
    echo "✓ 前端响应正常 (HTTP $HTTP_CODE)"
else
    echo "✗ 前端响应异常 (HTTP $HTTP_CODE)"
fi
echo ""

# 5. 检查配置文件
echo "[5] 检查配置文件"
echo "--------------------------------"
if [ -f "/root/AI-web-mcpmode/frontend/config.json" ]; then
    echo "✓ 前端配置存在"
    WS_URL=$(cat /root/AI-web-mcpmode/frontend/config.json | python3 -c "import json,sys; print(json.load(sys.stdin)['api']['wsUrl'])" 2>/dev/null)
    echo "  WebSocket URL: $WS_URL"
else
    echo "✗ 前端配置不存在"
fi

if [ -f "/root/AI-web-mcpmode/backend/.env" ]; then
    echo "✓ 后端配置存在"
else
    echo "✗ 后端配置不存在"
fi
echo ""

# 6. 检查最近的WebSocket连接
echo "[6] 最近的WebSocket连接"
echo "--------------------------------"
tail -20 /root/AI-web-mcpmode/backend/backend.log | grep -E "WebSocket|连接|connection" | tail -10
echo ""

# 7. 检查最近的错误
echo "[7] 最近的错误"
echo "--------------------------------"
tail -50 /root/AI-web-mcpmode/backend/backend.log | grep -E "ERROR|错误|❌|403|500" | tail -5 || echo "无明显错误"
echo ""

# 8. 网络信息
echo "[8] 网络信息"
echo "--------------------------------"
echo "服务器IP: $(hostname -I | awk '{print $1}')"
echo "监听地址: 0.0.0.0:3000, 0.0.0.0:8003"
echo ""

# 9. 测试BTC API
echo "[9] 测试BTC数据获取"
echo "--------------------------------"
cd /root/AI-web-mcpmode/backend
python3 -c "
import asyncio
from btc_mining_tools import btc_mining_tools

async def test():
    result = await btc_mining_tools.get_btc_price()
    if result.get('success'):
        print(f\"✓ BTC价格获取成功: \${result['price_usd']:,.2f}\")
        print(f\"  数据来源: {result['source']}\")
    else:
        print(f\"✗ BTC价格获取失败: {result.get('error')}\")

asyncio.run(test())
" 2>&1
echo ""

# 10. 给出建议
echo "================================"
echo " 诊断建议"
echo "================================"
echo ""
echo "如果服务都正常，但页面无法访问："
echo "1. 清除浏览器缓存（Ctrl+F5）"
echo "2. 尝试无痕模式访问"
echo "3. 检查防火墙设置"
echo "4. 确认手机和服务器网络连通"
echo ""
echo "如果手机端一直转圈："
echo "1. 完全清除浏览器缓存"
echo "2. 关闭浏览器APP后重启"
echo "3. 尝试用电脑访问看是否正常"
echo "4. 查看上面的WebSocket连接日志"
echo ""
echo "访问地址: http://118.145.176.140:3000"
echo "================================"

