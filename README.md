# ⛏️ BTC 挖矿投资计算器

专注于比特币挖矿投资计算的AI智能助手，基于 DeepSeek API + FastAPI + WebSocket 构建。

## 核心特点

- ⛏️ **专注BTC挖矿**：只回答比特币挖矿投资相关问题
- 📊 **实时数据**：BTC价格、全网算力、挖矿难度
- 💰 **收益计算**：多维度挖矿收益分析和回本时间预测
- 🌐 **多API源**：币安、OKX、CoinGecko 自动切换
- 💬 **流式对话**：WebSocket 实时通信
- 📁 **对话历史**：SQLite 数据库存储

## 快速部署

```bash
cd /root/AI-web-mcpmode

# 启动服务（首次或重启）
bash start.sh

# 停止服务
bash stop.sh
```

访问：http://118.145.176.140:3000

## 项目结构

```
AI-web-mcpmode/
├── backend/
│   ├── main.py                # FastAPI 主程序
│   ├── mcp_agent.py           # BTC Agent 核心逻辑
│   ├── btc_mining_tools.py    # BTC 工具集（价格、网络、计算）
│   ├── database.py            # SQLite 数据库
│   ├── .env                   # API 配置（需配置）
│   └── requirements.txt       # Python 依赖
├── frontend/
│   ├── index.html             # 前端页面
│   ├── css/style.css          # 样式
│   └── js/                    # JavaScript
├── start.sh                   # 启动/重启脚本
├── stop.sh                    # 停止脚本
└── README.md                  # 本文档
```

## 配置说明

### 1. 环境变量 (`.env`)

在 `backend/.env` 中配置：

```env
OPENAI_API_KEY=sk-your-deepseek-api-key
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
OPENAI_TEMPERATURE=0.2
OPENAI_TIMEOUT=60
```

### 2. 前端配置 (`frontend/config.json`)

```json
{
  "backend": {
    "host": "118.145.176.140",
    "port": 8003
  },
  "api": {
    "baseUrl": "http://118.145.176.140:8003",
    "wsUrl": "ws://118.145.176.140:8003"
  }
}
```

## 功能说明

### 三大核心工具

1. **get_btc_price** - BTC 实时价格
   - 数据源：币安 → OKX → CoinGecko（自动切换）
   - 返回：美元/人民币价格、24h涨跌幅

2. **get_network_stats** - 网络统计
   - 数据源：Blockchain.info、BTC.com
   - 返回：全网算力、挖矿难度、区块高度

3. **calculate_mining_profit** - 收益计算
   - 参数：算力、功耗、电价、矿机价格等
   - 返回：日/月/年收益、回本时间、投资评分

### 使用示例

**问**："BTC现在的价格是多少？"  
**答**：调用 get_btc_price，返回实时价格（来自币安/OKX）

**问**："帮我计算：100TH/s，3000W，电价0.3元/度"  
**答**：调用 calculate_mining_profit，返回完整收益分析

**问**："今天天气怎么样？"  
**答**："抱歉，我是专注于BTC挖矿投资计算的智能助手..."（拒绝）

## 运维管理

### 启动服务

```bash
bash start.sh
```

- 自动停止旧服务
- 启动后端（端口 8003）
- 启动前端（端口 3000）
- 显示启动日志

### 停止服务

```bash
bash stop.sh
```

- 停止所有相关进程
- 清理端口占用

### 查看日志

```bash
# 后端日志（重要）
tail -f backend/backend.log

# 前端日志
tail -f frontend/frontend.log
```

### 检查服务状态

```bash
# 检查端口
ss -tlnp | grep -E ":(3000|8003)"

# 或
netstat -tlnp | grep -E ":(3000|8003)"
```

### 测试API

```bash
# 测试后端
curl http://localhost:8003/

# 测试工具列表
curl http://localhost:8003/api/tools

# 测试币安API
curl "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
```

## 技术架构

```
┌─────────────────────┐
│   用户浏览器 (3000)  │
└──────────┬──────────┘
           │ WebSocket + REST
           ▼
┌─────────────────────┐    ┌──────────────────┐
│  FastAPI (8003)     │───→│ DeepSeek API     │
│  - WebSocket        │    │  (AI 推理)        │
│  - REST API         │    └──────────────────┘
│  - BTC Agent        │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐    ┌──────────────────┐
│  BTC Mining Tools   │───→│ 外部 API         │
│  - 价格查询          │    │  - 币安          │
│  - 网络数据          │    │  - OKX           │
│  - 收益计算          │    │  - Blockchain    │
└─────────────────────┘    └──────────────────┘
```

## 故障排查

### 问题1：页面无法连接

**检查**：
```bash
# 查看后端日志
tail -50 backend/backend.log

# 检查端口
ss -tlnp | grep 8003
```

**常见原因**：
- 后端未启动
- 端口被占用
- 防火墙阻止

### 问题2：工具调用失败

**检查**：后端日志中的错误信息

**常见原因**：
- API无法访问（币安/OKX被墙）
- API密钥问题
- 网络超时

### 问题3：BTC工具未加载

**检查**：后端日志应该显示：
```
⛏️  添加 BTC 挖矿投资工具...
✅ 已添加 3 个 BTC 挖矿工具
```

**解决**：
```bash
bash start.sh  # 重启服务
```

## 依赖说明

### Python 依赖

```txt
fastapi>=0.115
uvicorn[standard]==0.24.0
websockets==12.0
langchain-core>=0.3.36
langchain-openai==0.2.11
aiohttp==3.9.1
aiosqlite==0.19.0
python-dotenv>=1.0.0
```

### API 依赖

- DeepSeek API（AI 推理）
- 币安 API（BTC 价格，国内可访问）
- OKX API（BTC 价格，国内备用）
- CoinGecko API（BTC 价格，国际备用）
- Blockchain.info（网络数据）

## 性能优化

- ✅ 60秒API缓存（减少请求）
- ✅ 异步IO（aiohttp）
- ✅ WebSocket长连接
- ✅ 多API自动切换
- ✅ 日志轮转（避免日志过大）

## 安全建议

1. **API密钥**：不要提交到Git
2. **端口安全**：配置防火墙规则
3. **定期备份**：数据库文件
4. **日志监控**：定期检查异常

## 更新日志

### 2025-11-10 - 简化版

- 移除外部MCP依赖
- 简化代码（600行→300行）
- 新增多API源（币安、OKX）
- 优化启动速度
- 统一运维脚本

## 常见问题

**Q: 为什么不用 mcp-crypto-price？**  
A: 外部MCP服务连接不稳定，改用本地多API源更可靠。

**Q: 币安API在国内能用吗？**  
A: 可以。币安API是首选，OKX是备用。

**Q: 如何更换DeepSeek为其他模型？**  
A: 修改 `.env` 中的 `OPENAI_BASE_URL` 和 `OPENAI_MODEL`。

**Q: 数据库在哪里？**  
A: `backend/chat_history.db`（SQLite）

**Q: 如何清空对话历史？**  
A: 删除或重命名 `backend/chat_history.db` 文件。

## License

MIT License

## 致谢

- FastAPI - Web 框架
- LangChain - AI 应用框架
- DeepSeek - AI 模型

---

⛏️ 挖矿有风险，投资需谨慎！
