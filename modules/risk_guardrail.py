#!/usr/bin/env python3
"""
模块6: risk-guardrail - 风控护栏
逻辑: 本地Python计算 (免费)
风控项: 最大回撤、波动率、集中度、流动性
输出: data/risk/
"""
import os
import json
import math
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# 默认风控参数
DEFAULT_RISK_PARAMS = {
    'max_drawdown': 0.20,       # 最大回撤 20%
    'max_volatility': 0.30,     # 最大波动率 30%
    'max_concentration': 0.30,  # 单只股票最大权重 30%
    'min_liquidity': 10000000,  # 最小日成交额 1000万
    'stop_loss': 0.08,          # 止损线 8%
    'take_profit': 0.20,        # 止盈线 20%
}


def load_market_data(date_str=None):
    """加载市场数据"""
    data_dir = Path(__file__).parent.parent / "data" / "market"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"market_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"market_{yesterday.strftime('%Y%m%d')}.json"
    
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def load_fundamental_data(date_str=None):
    """加载基本面数据"""
    data_dir = Path(__file__).parent.parent / "data" / "fundamental"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"fundamental_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"fundamental_{yesterday.strftime('%Y%m%d')}.json"
    
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def load_event_data(date_str=None):
    """加载事件数据"""
    data_dir = Path(__file__).parent.parent / "data" / "event"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"event_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"event_{yesterday.strftime('%Y%m%d')}.json"
    
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def calculate_max_drawdown(market_data, symbol):
    """计算最大回撤"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if len(data) < 5:
        return 0
    
    try:
        prices = [float(d.get('close', 0)) for d in data if d.get('close')]
        if len(prices) < 2:
            return 0
        
        peak = prices[0]
        max_dd = 0
        
        for price in prices:
            if price > peak:
                peak = price
            dd = (peak - price) / peak
            if dd > max_dd:
                max_dd = dd
        
        return round(max_dd, 3)
    except:
        return 0


def calculate_volatility(market_data, symbol):
    """计算波动率"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if len(data) < 5:
        return 0
    
    try:
        returns = []
        prices = [float(d.get('close', 0)) for d in data if d.get('close')]
        for i in range(1, len(prices)):
            ret = (prices[i] - prices[i-1]) / prices[i-1]
            returns.append(ret)
        
        if not returns:
            return 0
        
        mean_return = sum(returns) / len(returns)
        variance = sum((r - mean_return) ** 2 for r in returns) / len(returns)
        volatility = math.sqrt(variance * 252)  # 年化波动率
        
        return round(volatility, 3)
    except:
        return 0


def check_liquidity(market_data, symbol):
    """检查流动性"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if not data:
        return False
    
    try:
        # 最新的成交额
        latest = data[-1]
        amount = float(latest.get('amount', 0))
        return amount >= DEFAULT_RISK_PARAMS['min_liquidity']
    except:
        return False


def check_concentration(weights):
    """检查集中度"""
    if not weights:
        return True
    
    max_weight = max(weights.values()) if weights else 0
    return max_weight <= DEFAULT_RISK_PARAMS['max_concentration']


def check_risk_metrics(stock_data, market_data, event_data, symbol):
    """检查单个股票的风控指标"""
    issues = []
    warnings = []
    
    # 最大回撤
    max_dd = calculate_max_drawdown(market_data, symbol)
    if max_dd > DEFAULT_RISK_PARAMS['max_drawdown']:
        issues.append(f"最大回撤 {max_dd*100:.1f}% 超过阈值 {DEFAULT_RISK_PARAMS['max_drawdown']*100:.0f}%")
    elif max_dd > DEFAULT_RISK_PARAMS['max_drawdown'] * 0.8:
        warnings.append(f"最大回撤 {max_dd*100:.1f}% 接近阈值")
    
    # 波动率
    vol = calculate_volatility(market_data, symbol)
    if vol > DEFAULT_RISK_PARAMS['max_volatility']:
        issues.append(f"波动率 {vol*100:.1f}% 超过阈值 {DEFAULT_RISK_PARAMS['max_volatility']*100:.0f}%")
    elif vol > DEFAULT_RISK_PARAMS['max_volatility'] * 0.8:
        warnings.append(f"波动率 {vol*100:.1f}% 接近阈值")
    
    # 流动性
    if not check_liquidity(market_data, symbol):
        warnings.append(f"日成交额低于 {DEFAULT_RISK_PARAMS['min_liquidity']/100000000:.1f}亿")
    
    # 事件冲击
    event = event_data.get('stocks', {}).get(symbol, {})
    impact = event.get('impact_score', 0)
    if impact < -0.5:
        issues.append(f"负面事件冲击得分 {impact:.2f}")
    elif impact < -0.3:
        warnings.append(f"存在负面事件风险")
    
    # 基本面风险 - Tushare返回的debt_to_assets已经是百分比形式(如94.12表示94.12%)
    # 需要转换为0-1范围
    fundamental = stock_data.get('derived', {})
    debt_ratio = (fundamental.get('debt_ratio', 0) or 0) / 100 if fundamental.get('debt_ratio', 0) else 0
    if debt_ratio > 0.8:
        issues.append(f"资产负债率 {debt_ratio*100:.1f}% 过高")
    elif debt_ratio > 0.7:
        warnings.append(f"资产负债率 {debt_ratio*100:.1f}% 偏高")
    
    return {
        'max_drawdown': max_dd,
        'volatility': vol,
        'liquidity_ok': check_liquidity(market_data, symbol),
        'issues': issues,
        'warnings': warnings,
        'risk_score': len(issues) * 0.3 + len(warnings) * 0.1
    }


def calculate_portfolio_risk(portfolio_weights, stock_risks):
    """计算组合整体风险"""
    total_risk = 0
    
    for symbol, weight in portfolio_weights.items():
        risk = stock_risks.get(symbol, {})
        total_risk += risk.get('risk_score', 0) * weight
    
    return round(total_risk, 3)


def generate_risk_alerts(stock_risks):
    """生成风险预警"""
    alerts = []
    
    high_risk = [(s, r) for s, r in stock_risks.items() if r.get('risk_score', 0) > 0.2]
    if high_risk:
        alerts.append({
            'level': 'high',
            'message': f"发现 {len(high_risk)} 只高风险股票，建议调整"
        })
    
    for symbol, risk in stock_risks.items():
        if risk.get('issues'):
            alerts.append({
                'level': 'critical',
                'symbol': symbol,
                'message': f"{symbol}: {', '.join(risk['issues'])}"
            })
    
    return alerts


def run(config):
    """主函数"""
    logger.info("开始风控护栏检查...")
    
    output_dir = Path(__file__).parent.parent / "data" / "risk"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载数据
    market_data = load_market_data()
    fundamental_data = load_fundamental_data()
    event_data = load_event_data()
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'params': DEFAULT_RISK_PARAMS,
        'stocks': {},
        'alerts': []
    }
    
    stock_risks = {}
    
    for symbol in stock_pool:
        fundamental = fundamental_data.get('stocks', {}).get(symbol, {})
        
        risk = check_risk_metrics(fundamental, market_data, event_data, symbol)
        stock_risks[symbol] = risk
        
        results['stocks'][symbol] = risk
        
        if risk.get('issues'):
            logger.warning(f"  ⚠️ {symbol}: {len(risk['issues'])} 个问题")
        elif risk.get('warnings'):
            logger.info(f"  ⚡ {symbol}: {len(risk['warnings'])} 个警告")
        else:
            logger.info(f"  ✅ {symbol}: 风控通过")
    
    # 生成预警
    results['alerts'] = generate_risk_alerts(stock_risks)
    
    # 保存结果
    output_file = output_dir / f"risk_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"风控检查已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
