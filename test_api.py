#!/usr/bin/env python3
"""
快速测试 BTC API
"""

import asyncio
import sys
sys.path.append('/root/AI-web-mcpmode/backend')

from btc_mining_tools import btc_mining_tools

async def test_apis():
    print("=" * 60)
    print("测试 BTC API")
    print("=" * 60)
    
    # 测试1：获取BTC价格
    print("\n[1] 测试BTC价格API...")
    price_result = await btc_mining_tools.get_btc_price()
    if price_result.get("success"):
        print(f"✓ 价格: ${price_result['price_usd']:,.2f} / ¥{price_result['price_cny']:,.2f}")
        print(f"  来源: {price_result['source']}")
        print(f"  24h涨跌: {price_result.get('change_24h', 0):.2f}%")
    else:
        print(f"✗ 失败: {price_result.get('error')}")
    
    # 测试2：获取网络数据
    print("\n[2] 测试网络数据API...")
    network_result = await btc_mining_tools.get_network_stats()
    if network_result.get("success"):
        print(f"✓ 算力: {network_result['hash_rate_eh']:.2f} EH/s")
        print(f"  难度: {network_result.get('difficulty', 0):,.0f}")
        print(f"  区块: {network_result.get('block_height', 0):,}")
        print(f"  来源: {network_result['source']}")
    else:
        print(f"✗ 失败: {network_result.get('error')}")
    
    # 测试3：计算挖矿收益
    print("\n[3] 测试挖矿收益计算...")
    profit_result = await btc_mining_tools.calculate_mining_profit(
        hashrate_th=100,
        power_w=3000,
        electricity_price=0.3,
        machine_price=15000,
        pool_fee=0.02
    )
    if profit_result.get("success"):
        daily = profit_result['daily']
        investment = profit_result['investment']
        print(f"✓ 每日收益:")
        print(f"  产出: {daily['btc']:.8f} BTC")
        print(f"  收入: ¥{daily['income_cny']:,.2f}")
        print(f"  电费: ¥{daily['electricity_cost']:,.2f}")
        print(f"  净收益: ¥{daily['net_income']:,.2f}")
        print(f"\n  回本时间: {investment['payback_months']:.1f}个月")
        print(f"  投资评分: {investment['investment_score']}分 - {investment['score_description']}")
    else:
        print(f"✗ 失败: {profit_result.get('error')}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_apis())

