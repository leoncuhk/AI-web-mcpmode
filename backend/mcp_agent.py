"""
简化版 MCP Agent - 专注于BTC挖矿投资
移除所有外部MCP服务器依赖，只使用本地BTC工具
"""

import os
import json
import asyncio
from typing import Dict, List, Any, AsyncGenerator, Optional
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv, find_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
import contextvars

# 导入BTC挖矿工具
from btc_mining_tools import btc_mining_tools


class WebMCPAgent:
    """Web版MCP智能体 - BTC挖矿专用简化版"""

    def __init__(self):
        self.llm = None
        self.llm_tools = None
        self.tools = []
        self.tools_by_server = {}
        
        # 加载环境变量
        try:
            load_dotenv(find_dotenv(), override=True)
        except Exception:
            pass

        # 从环境变量读取配置
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "").strip()
        self.model_name = os.getenv("OPENAI_MODEL", "deepseek-chat").strip()

        try:
            self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))
        except:
            self.temperature = 0.2
        try:
            self.timeout = int(os.getenv("OPENAI_TIMEOUT", "60"))
        except:
            self.timeout = 60

        # 会话上下文
        self.session_contexts: Dict[str, Dict[str, Any]] = {}
        self._current_session_id_ctx: contextvars.ContextVar = contextvars.ContextVar("current_session_id", default=None)

    async def initialize(self):
        """初始化智能体"""
        try:
            print("=" * 60)
            print("🚀 BTC 挖矿投资 Agent 初始化")
            print("=" * 60)
            
            # 检查API密钥
            if not self.api_key:
                raise RuntimeError("缺少 OPENAI_API_KEY，请检查 .env 文件")
            print(f"✓ API密钥已配置")
            print(f"✓ 模型: {self.model_name}")
            print(f"✓ API地址: {self.base_url}")

            # 初始化大模型
            base_llm = ChatOpenAI(
                model=self.model_name,
                temperature=self.temperature,
                timeout=self.timeout,
                max_retries=3,
            )
            self.llm = base_llm

            # 添加本地BTC挖矿工具
            print("\n⛏️  添加 BTC 挖矿投资工具...")
            
            # 定义工具的输入schema
            class BTCPriceInput(BaseModel):
                pass
            
            class NetworkStatsInput(BaseModel):
                pass
            
            class MiningProfitInput(BaseModel):
                hashrate_th: float = Field(description="矿机算力（TH/s）")
                power_w: float = Field(description="矿机功耗（W）")
                electricity_price: float = Field(description="电价（元/度）")
                machine_price: Optional[float] = Field(default=None, description="矿机价格（元）")
                pool_fee: float = Field(default=0.02, description="矿池手续费比例")
                transport_cost: Optional[float] = Field(default=None, description="运输成本（元）")
                customs_duty: float = Field(default=0, description="海关关税比例")
                power_loss: float = Field(default=0.05, description="电损比例")
                uptime: float = Field(default=0.95, description="在线率")
                maintenance_cost: float = Field(default=0.02, description="运维成本比例")
            
            # 创建工具实例
            btc_price_tool = StructuredTool(
                name="get_btc_price",
                description="获取比特币(BTC)实时价格，包括美元价格、人民币价格、24小时涨跌幅等。优先使用国内API（币安、OKX）",
                func=lambda: asyncio.run(btc_mining_tools.get_btc_price()),
                coroutine=btc_mining_tools.get_btc_price,
                args_schema=BTCPriceInput
            )
            
            network_stats_tool = StructuredTool(
                name="get_network_stats",
                description="获取比特币网络统计数据，包括全网算力(EH/s)、挖矿难度、区块数量等",
                func=lambda: asyncio.run(btc_mining_tools.get_network_stats()),
                coroutine=btc_mining_tools.get_network_stats,
                args_schema=NetworkStatsInput
            )
            
            mining_profit_tool = StructuredTool(
                name="calculate_mining_profit",
                description="计算BTC挖矿收益，包括日/月/年收益、电费成本、回本时间、投资评分等。需要提供矿机算力、功耗、电价等参数",
                func=lambda **kwargs: asyncio.run(btc_mining_tools.calculate_mining_profit(**kwargs)),
                coroutine=btc_mining_tools.calculate_mining_profit,
                args_schema=MiningProfitInput
            )
            
            # 添加到工具列表
            local_btc_tools = [btc_price_tool, network_stats_tool, mining_profit_tool]
            self.tools.extend(local_btc_tools)
            self.tools_by_server["btc_mining_local"] = local_btc_tools
            
            print(f"✅ 已添加 {len(local_btc_tools)} 个 BTC 挖矿工具:")
            for tool in local_btc_tools:
                print(f"   • {tool.name}")

            # 创建工具判定实例
            self.llm_tools = base_llm.bind_tools(self.tools)

            print("\n" + "=" * 60)
            print("✅ BTC 挖矿投资 Agent 启动成功！")
            print("=" * 60)
            return True

        except Exception as e:
            import traceback
            print(f"❌ 初始化失败: {e}")
            print(f"📋 详细错误:")
            traceback.print_exc()
            return False

    async def close(self):
        """关闭智能体，清理资源"""
        return True
    
    def get_tools_info(self) -> Dict[str, Any]:
        """获取工具信息（供API接口使用）"""
        tools_list = []
        for tool in self.tools:
            tools_list.append({
                "name": tool.name,
                "description": tool.description,
                "args": tool.args if hasattr(tool, 'args') else {}
            })
        
        return {
            "total_count": len(self.tools),
            "tools": tools_list,
            "servers": list(self.tools_by_server.keys())
        }

    def _get_tools_system_prompt(self) -> str:
        """BTC挖矿投资专用系统提示词"""
        now = datetime.now()
        current_date = now.strftime("%Y年%m月%d日")
        current_weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][now.weekday()]
        return (
            f"今天是 {current_date}（{current_weekday}）。你是一个专业的 **BTC 挖矿投资计算 Agent**。\n\n"
            "🎯 **核心定位**：\n"
            "- 你只回答与比特币（BTC）挖矿投资相关的问题\n"
            "- 包括但不限于：矿机选型、挖矿收益计算、回本时间分析、电价成本、全网算力、挖矿难度等\n"
            "- 对于与BTC挖矿无关的问题，礼貌地告知用户：\"抱歉，我是专注于BTC挖矿投资计算的智能助手。请问您有关于比特币挖矿投资的问题吗？\"\n\n"
            "📊 **你的能力**：\n"
            "1. 获取BTC实时价格（美元/人民币）- 使用国内API（币安、OKX）\n"
            "2. 查询全网算力、挖矿难度等网络数据\n"
            "3. 计算矿机挖矿收益（日/月/年）\n"
            "4. 分析回本时间和投资回报率\n"
            "5. 评估不同矿机型号的投资价值\n"
            "6. 提供挖矿成本分析（电费、运维、折旧等）\n\n"
            "💡 **工作原则**：\n"
            "- 使用工具获取实时数据，确保计算准确\n"
            "- 提供详细的计算过程和结果解释\n"
            "- 给出专业的投资建议和风险提示\n"
            "- 始终提醒：挖矿有风险，投资需谨慎\n\n"
            "🔧 **工具使用**：\n"
            "- 当需要获取BTC价格、网络数据或计算收益时，使用可用的工具\n"
            "- 如果决定使用工具，请只输出 tool_calls，不要同时输出自然语言回答\n"
            "- 如果决定不使用工具，请直接提供专业的中文回答\n"
        )

    async def chat_stream(
        self,
        user_input: str,
        history: Optional[List[Dict[str, Any]]] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式对话接口
        """
        if not user_input or not user_input.strip():
            yield {"type": "error", "content": "输入为空"}
            return

        try:
            # 设置当前会话ID
            if session_id:
                self._current_session_id_ctx.set(session_id)
            
            # 构建消息历史
            shared_history: List[Dict[str, Any]] = []
            if history:
                for record in history:
                    if record.get("role") == "user":
                        shared_history.append({"role": "user", "content": record["content"]})
                    elif record.get("role") == "assistant":
                        shared_history.append({"role": "assistant", "content": record["content"]})
            
            # 添加当前用户输入
            shared_history.append({"role": "user", "content": user_input})

            # 使用带工具的LLM进行推理
            tools_messages = [
                {"role": "system", "content": self._get_tools_system_prompt()}
            ] + shared_history

            # 流式调用
            final_content = ""
            tool_calls_check = None
            
            async for chunk in self.llm_tools.astream(tools_messages):
                # 检查是否有工具调用（只保留第一次有名字的tool_calls）
                if hasattr(chunk, 'tool_calls') and chunk.tool_calls:
                    # 只在还没有tool_calls或者新的有名字时才更新
                    for tc in chunk.tool_calls:
                        if tc.get('name'):  # 只有name不为空才使用
                            if not tool_calls_check:
                                tool_calls_check = chunk.tool_calls
                                print(f"✓ 捕获到工具调用: {[tc.get('name') for tc in chunk.tool_calls]}")
                            break
                
                # 收集文本内容
                if hasattr(chunk, 'content') and chunk.content:
                    final_content += chunk.content
                    yield {"type": "ai_response_chunk", "content": chunk.content}
            
            # 如果有工具调用，执行工具并生成最终回复
            if tool_calls_check and len(tool_calls_check) > 0:
                tool_results = []
                
                for tool_call in tool_calls_check:
                    # tool_call 可能是字典或对象，兼容处理
                    if isinstance(tool_call, dict):
                        tool_name = tool_call.get('name', '')
                        tool_args = tool_call.get('args', {})
                    else:
                        tool_name = getattr(tool_call, 'name', '')
                        tool_args = getattr(tool_call, 'args', {})
                    
                    yield {"type": "tool_start", "tool_name": tool_name, "progress": "执行中..."}
                    
                    # 查找并执行工具
                    tool_found = None
                    for t in self.tools:
                        if t.name == tool_name:
                            tool_found = t
                            break
                    
                    if tool_found:
                        try:
                            result = await tool_found.coroutine(**tool_args)
                            yield {"type": "tool_end", "tool_name": tool_name, "result": result}
                            tool_results.append({
                                "tool_name": tool_name,
                                "result": result
                            })
                        except Exception as e:
                            error_msg = f"工具执行失败: {str(e)}"
                            yield {
                                "type": "tool_error",
                                "tool_name": tool_name,
                                "error": error_msg
                            }
                            tool_results.append({
                                "tool_name": tool_name,
                                "error": error_msg
                            })
                    else:
                        yield {
                            "type": "tool_error",
                            "tool_name": tool_name,
                            "error": "工具未找到"
                        }
                
                # 工具执行完成后，生成最终回复
                if tool_results:
                    yield {"type": "ai_response_start"}
                    
                    # 构建工具结果的文本描述
                    tool_summary = "\n\n"
                    for tr in tool_results:
                        if "error" in tr:
                            tool_summary += f"❌ {tr['tool_name']}: {tr['error']}\n"
                        else:
                            # 格式化工具结果
                            result = tr["result"]
                            if tr["tool_name"] == "get_btc_price":
                                if result.get("success"):
                                    tool_summary += f"📊 **比特币当前价格**：\n"
                                    tool_summary += f"- 美元: ${result['price_usd']:,.2f}\n"
                                    tool_summary += f"- 人民币: ¥{result['price_cny']:,.2f}\n"
                                    if result.get('change_24h'):
                                        tool_summary += f"- 24h涨跌: {result['change_24h']:+.2f}%\n"
                                    tool_summary += f"- 数据来源: {result.get('source', 'Unknown')}\n"
                                    if result.get('note'):
                                        tool_summary += f"- ⚠️ {result['note']}\n"
                                else:
                                    tool_summary += f"❌ 获取价格失败: {result.get('error', 'Unknown')}\n"
                            
                            elif tr["tool_name"] == "get_network_stats":
                                if result.get("success"):
                                    tool_summary += f"\n⛏️ **网络数据**：\n"
                                    tool_summary += f"- 全网算力: {result['hash_rate_eh']:.2f} EH/s\n"
                                    if result.get('difficulty'):
                                        tool_summary += f"- 挖矿难度: {result['difficulty']:,.0f}\n"
                                    if result.get('block_height'):
                                        tool_summary += f"- 区块高度: {result['block_height']:,}\n"
                                    tool_summary += f"- 数据来源: {result.get('source', 'Unknown')}\n"
                            
                            elif tr["tool_name"] == "calculate_mining_profit":
                                if result.get("success"):
                                    daily = result['daily']
                                    monthly = result['monthly']
                                    investment = result['investment']
                                    cost = result['cost_analysis']
                                    
                                    tool_summary += f"\n💰 **挖矿收益分析**：\n\n"
                                    tool_summary += f"**每日收益**：\n"
                                    tool_summary += f"- 产出: {daily['btc']:.8f} BTC\n"
                                    tool_summary += f"- 收入: ¥{daily['income_cny']:,.2f}\n"
                                    tool_summary += f"- 电费: ¥{daily['electricity_cost']:,.2f}\n"
                                    tool_summary += f"- 净收益: ¥{daily['net_income']:,.2f}\n"
                                    tool_summary += f"- 每TH收益: ¥{daily['revenue_per_th']:.2f}/TH\n\n"
                                    
                                    tool_summary += f"**每月收益**：\n"
                                    tool_summary += f"- 产出: {monthly['btc']:.8f} BTC\n"
                                    tool_summary += f"- 净收益: ¥{monthly['net_income']:,.2f}\n\n"
                                    
                                    tool_summary += f"**成本分析**：\n"
                                    tool_summary += f"- 电费占比: {cost['electricity_ratio']:.2f}%\n"
                                    tool_summary += f"- 挖一枚BTC成本: ¥{cost['cost_per_btc_cny']:,.2f}\n"
                                    tool_summary += f"- 日耗电量: {cost['daily_power_kwh']:.2f} 度\n\n"
                                    
                                    if investment.get('payback_months'):
                                        tool_summary += f"**投资回报**：\n"
                                        tool_summary += f"- 回本时间: {investment['payback_months']:.1f} 个月\n"
                                        tool_summary += f"- 投资评分: {investment['investment_score']}分\n"
                                        tool_summary += f"- 评价: {investment['score_description']}\n"
                                    
                                    if result.get('warning'):
                                        tool_summary += f"\n⚠️ {result['warning']}\n"
                    
                    # 输出格式化的结果
                    for char in tool_summary:
                        yield {"type": "ai_response_chunk", "content": char}
                    
                    yield {"type": "ai_response_end"}
            
            yield {"type": "done"}

        except Exception as e:
            import traceback
            error_msg = f"对话错误: {str(e)}"
            print(error_msg)
            traceback.print_exc()
            yield {"type": "error", "content": error_msg}
