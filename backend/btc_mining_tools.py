"""
BTC 挖矿投资计算工具 - 国内网络优化版
使用blockchain.info等国内可访问的API
"""

import aiohttp
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
import json


class BTCMiningTools:
    """BTC挖矿投资工具集 - 国内网络优化版"""
    
    def __init__(self):
        self.cache = {}
        self.cache_time = {}
        self.cache_duration = 60  # 缓存60秒
        
        # 汇率
        self.usd_to_cny = 7.2
        
        # 使用最近的BTC估算价格（根据实际行情定期更新）
        self.fallback_price_usd = 95000.0
    
    async def get_btc_price(self) -> Dict[str, Any]:
        """
        获取BTC实时价格
        优先使用blockchain.info（国内可访问）
        """
        cache_key = "btc_price"
        
        # 检查缓存
        if cache_key in self.cache:
            cache_age = (datetime.now() - self.cache_time[cache_key]).seconds
            if cache_age < self.cache_duration:
                print(f"✓ 使用缓存的BTC价格（{cache_age}秒前）")
                return self.cache[cache_key]
        
        # 方案1：blockchain.info（国内可访问，最可靠）
        try:
            print("正在从 Blockchain.info 获取BTC价格...")
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://blockchain.info/ticker",
                    timeout=aiohttp.ClientTimeout(total=8)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        usd_data = data.get('USD', {})
                        price_usd = float(usd_data.get('last', 0))
                        
                        if price_usd > 0:
                            result = {
                                "success": True,
                                "price_usd": round(price_usd, 2),
                                "price_cny": round(price_usd * self.usd_to_cny, 2),
                                "change_24h": 0,  # blockchain.info不提供24h变化
                                "volume_24h_usd": 0,
                                "source": "Blockchain.info",
                                "timestamp": datetime.now().isoformat()
                            }
                            
                            # 缓存结果并更新备用价格
                            self.cache[cache_key] = result
                            self.cache_time[cache_key] = datetime.now()
                            self.fallback_price_usd = price_usd
                            
                            print(f"✓ 成功从 Blockchain.info 获取BTC价格: ${price_usd:,.2f}")
                            return result
                            
        except Exception as e:
            print(f"❌ Blockchain.info API失败: {str(e)[:100]}")
        
        # 方案2：coindesk API（备用）
        try:
            print("正在从 CoinDesk 获取BTC价格...")
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.coindesk.com/v1/bpi/currentprice/USD.json",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        price_usd = float(data['bpi']['USD']['rate'].replace(',', ''))
                        
                        result = {
                            "success": True,
                            "price_usd": round(price_usd, 2),
                            "price_cny": round(price_usd * self.usd_to_cny, 2),
                            "change_24h": 0,
                            "volume_24h_usd": 0,
                            "source": "CoinDesk",
                            "timestamp": datetime.now().isoformat()
                        }
                        
                        self.cache[cache_key] = result
                        self.cache_time[cache_key] = datetime.now()
                        self.fallback_price_usd = price_usd
                        
                        print(f"✓ 成功从 CoinDesk 获取BTC价格: ${price_usd:,.2f}")
                        return result
                        
        except Exception as e:
            print(f"❌ CoinDesk API失败: {str(e)[:100]}")
        
        # 方案3：使用智能估算价格（基于最近行情）
        print(f"⚠️ 使用估算价格: ${self.fallback_price_usd:,.2f}")
        
        result = {
            "success": True,
            "price_usd": self.fallback_price_usd,
            "price_cny": round(self.fallback_price_usd * self.usd_to_cny, 2),
            "change_24h": 0,
            "volume_24h_usd": 0,
            "source": "Estimated",
            "timestamp": datetime.now().isoformat(),
            "note": "⚠️ 当前使用估算价格，计算结果仅供参考"
        }
        
        # 也缓存估算价格，避免频繁提示
        self.cache[cache_key] = result
        self.cache_time[cache_key] = datetime.now()
        
        return result
    
    async def get_network_stats(self) -> Dict[str, Any]:
        """
        获取BTC网络统计数据
        使用 blockchain.info（国内可访问）
        """
        cache_key = "network_stats"
        
        # 检查缓存
        if cache_key in self.cache:
            cache_age = (datetime.now() - self.cache_time[cache_key]).seconds
            if cache_age < self.cache_duration:
                print(f"✓ 使用缓存的网络数据（{cache_age}秒前）")
                return self.cache[cache_key]
        
        # 方案1：blockchain.info（最可靠）
        try:
            async with aiohttp.ClientSession() as session:
                # 获取难度
                async with session.get(
                    "https://blockchain.info/q/getdifficulty",
                    timeout=aiohttp.ClientTimeout(total=8)
                ) as response:
                    if response.status == 200:
                        difficulty = float(await response.text())
                        
                        # 获取区块高度
                        async with session.get(
                            "https://blockchain.info/q/getblockcount",
                            timeout=aiohttp.ClientTimeout(total=8)
                        ) as height_response:
                            if height_response.status == 200:
                                block_height = int(await height_response.text())
                            else:
                                block_height = 0
                        
                        # 从难度计算算力：算力(H/s) = 难度 * 2^32 / 600秒
                        hash_rate = difficulty * (2 ** 32) / 600
                        hash_rate_eh = hash_rate / (10 ** 18)  # 转换为 EH/s
                        
                        result = {
                            "success": True,
                            "difficulty": round(difficulty, 2),
                            "hash_rate_eh": round(hash_rate_eh, 2),
                            "block_height": block_height,
                            "source": "Blockchain.info",
                            "timestamp": datetime.now().isoformat()
                        }
                        
                        # 缓存结果
                        self.cache[cache_key] = result
                        self.cache_time[cache_key] = datetime.now()
                        
                        print(f"✓ 成功获取网络数据: 难度={difficulty:,.0f}, 算力={hash_rate_eh:.2f} EH/s")
                        return result
                        
        except Exception as e:
            print(f"❌ Blockchain.info 网络数据失败: {str(e)[:100]}")
        
        # 兜底方案：使用合理估算值（基于2025年1月实际数据）
        print("⚠️ 使用估算的网络数据")
        return {
            "success": True,
            "difficulty": 110000000000000,  # 约110T难度
            "hash_rate_eh": 800,  # 约800 EH/s
            "block_height": 870000,  # 估算
            "source": "Estimated",
            "timestamp": datetime.now().isoformat(),
            "note": "使用估算数据"
        }
    
    async def calculate_mining_profit(
        self,
        hashrate_th: float,
        power_w: float,
        electricity_price: float,
        machine_price: Optional[float] = None,
        pool_fee: float = 0.02,
        transport_cost: Optional[float] = None,
        customs_duty: float = 0,
        power_loss: float = 0.05,
        uptime: float = 0.95,
        maintenance_cost: float = 0.02
    ) -> Dict[str, Any]:
        """
        计算挖矿收益
        
        参数：
        - hashrate_th: 算力（TH/s）
        - power_w: 功耗（W）
        - electricity_price: 电价（元/度）
        - machine_price: 矿机价格（元）
        - pool_fee: 矿池手续费（默认2%）
        - transport_cost: 运输成本（元）
        - customs_duty: 关税比例（默认0）
        - power_loss: 电损比例（默认5%）
        - uptime: 在线率（默认95%）
        - maintenance_cost: 运维成本比例（默认2%）
        """
        try:
            print(f"\n⛏️  开始计算挖矿收益...")
            print(f"   算力: {hashrate_th} TH/s")
            print(f"   功耗: {power_w} W")
            print(f"   电价: {electricity_price} 元/度")
            
            # 获取实时数据
            price_data = await self.get_btc_price()
            network_data = await self.get_network_stats()
            
            btc_price_usd = price_data["price_usd"]
            btc_price_cny = price_data["price_cny"]
            hash_rate_eh = network_data.get("hash_rate_eh", 800)
            
            print(f"   BTC价格: ${btc_price_usd:,.2f} / ¥{btc_price_cny:,.2f}")
            print(f"   全网算力: {hash_rate_eh:.2f} EH/s")
            print(f"   数据来源: {price_data.get('source', 'Unknown')}")
            
            # === 核心计算 ===
            
            # 1. 每日产出计算
            daily_btc_total = 900  # 全网每天约900 BTC
            
            user_hashrate_th = hashrate_th * uptime
            network_hashrate_th = hash_rate_eh * 1000
            hashrate_ratio = user_hashrate_th / network_hashrate_th if network_hashrate_th > 0 else 0
            
            daily_btc_raw = daily_btc_total * hashrate_ratio
            daily_btc = daily_btc_raw * (1 - pool_fee)
            
            print(f"   算力占比: {hashrate_ratio * 100:.8f}%")
            print(f"   每日产出: {daily_btc:.8f} BTC")
            
            # 2. 收益计算
            daily_income_usd = daily_btc * btc_price_usd
            daily_income_cny = daily_btc * btc_price_cny
            monthly_income_cny = daily_income_cny * 30
            yearly_income_cny = daily_income_cny * 365
            
            # 3. 电费成本
            daily_power_kwh = (power_w / 1000) * 24 * (1 + power_loss)
            daily_electricity_cost = daily_power_kwh * electricity_price
            monthly_electricity_cost = daily_electricity_cost * 30
            yearly_electricity_cost = daily_electricity_cost * 365
            
            print(f"   每日电费: ¥{daily_electricity_cost:.2f}")
            
            # 4. 净收益
            daily_net_income_cny = daily_income_cny - daily_electricity_cost
            daily_net_after_maintenance = daily_net_income_cny * (1 - maintenance_cost)
            monthly_net_income_cny = daily_net_after_maintenance * 30
            yearly_net_income_cny = daily_net_after_maintenance * 365
            
            electricity_ratio = (daily_electricity_cost / daily_income_cny * 100) if daily_income_cny > 0 else 0
            
            print(f"   电费占比: {electricity_ratio:.1f}%")
            print(f"   每日净收益: ¥{daily_net_after_maintenance:.2f}")
            
            # 5. 回本时间
            total_investment = 0
            if machine_price:
                total_investment += machine_price
            if transport_cost:
                total_investment += transport_cost
            if customs_duty > 0 and machine_price:
                total_investment += machine_price * customs_duty
            
            payback_days = None
            payback_months = None
            investment_score = 0
            
            if total_investment > 0 and daily_net_after_maintenance > 0:
                payback_days = total_investment / daily_net_after_maintenance
                payback_months = payback_days / 30
                
                # 投资评分
                if payback_months <= 6:
                    investment_score = 95
                elif payback_months <= 12:
                    investment_score = 90 - int((payback_months - 6) * 2)
                elif payback_months <= 24:
                    investment_score = 84 - int((payback_months - 12))
                else:
                    investment_score = max(0, 72 - int((payback_months - 24) * 2))
                
                print(f"   回本时间: {payback_days:.0f}天 ({payback_months:.1f}个月)")
                print(f"   投资评分: {investment_score}分")
            
            # 6. 每TH收益
            revenue_per_th_daily = daily_net_after_maintenance / hashrate_th if hashrate_th > 0 else 0
            revenue_per_th_monthly = revenue_per_th_daily * 30
            
            # 7. 挖一枚BTC的成本
            cost_per_btc = daily_electricity_cost / daily_btc if daily_btc > 0 else 0
            
            # 构建结果
            result = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                
                # 基础信息
                "btc_price_usd": btc_price_usd,
                "btc_price_cny": btc_price_cny,
                "network_hashrate_eh": hash_rate_eh,
                "data_source": price_data.get('source', 'Unknown'),
                
                # 日收益
                "daily": {
                    "btc": round(daily_btc, 8),
                    "income_cny": round(daily_income_cny, 2),
                    "electricity_cost": round(daily_electricity_cost, 2),
                    "net_income": round(daily_net_after_maintenance, 2),
                    "revenue_per_th": round(revenue_per_th_daily, 2)
                },
                
                # 月收益
                "monthly": {
                    "btc": round(daily_btc * 30, 8),
                    "income_cny": round(monthly_income_cny, 2),
                    "electricity_cost": round(monthly_electricity_cost, 2),
                    "net_income": round(monthly_net_income_cny, 2),
                    "revenue_per_th": round(revenue_per_th_monthly, 2)
                },
                
                # 年收益
                "yearly": {
                    "btc": round(daily_btc * 365, 8),
                    "income_cny": round(yearly_income_cny, 2),
                    "electricity_cost": round(yearly_electricity_cost, 2),
                    "net_income": round(yearly_net_income_cny, 2)
                },
                
                # 成本分析
                "cost_analysis": {
                    "electricity_ratio": round(electricity_ratio, 2),
                    "cost_per_btc_cny": round(cost_per_btc, 2),
                    "daily_power_kwh": round(daily_power_kwh, 2)
                },
                
                # 投资分析
                "investment": {
                    "total_investment": total_investment,
                    "payback_days": round(payback_days, 0) if payback_days else None,
                    "payback_months": round(payback_months, 1) if payback_months else None,
                    "investment_score": investment_score,
                    "score_description": self._get_score_description(investment_score)
                }
            }
            
            # 添加数据来源提示
            if price_data.get('source') == 'Estimated':
                result['warning'] = "⚠️ 价格为估算值，计算结果仅供参考"
            
            print(f"\n✅ 计算完成！")
            return result
            
        except Exception as e:
            import traceback
            print(f"❌ 计算失败: {str(e)}")
            traceback.print_exc()
            return {
                "success": False,
                "error": f"计算失败: {str(e)}"
            }
    
    def _get_score_description(self, score: int) -> str:
        """获取投资评分描述"""
        if score >= 95:
            return "🔥 最牛方案"
        elif score >= 90:
            return "😊 优秀方案"
        elif score >= 80:
            return "👍 不错方案"
        elif score >= 70:
            return "👌 一般方案"
        elif score >= 60:
            return "⚠️ 谨慎考虑"
        else:
            return "❌ 建议买现货"


# 创建全局实例
btc_mining_tools = BTCMiningTools()
