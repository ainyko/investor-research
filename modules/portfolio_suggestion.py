#!/usr/bin/env python3
"""
模块7: portfolio-suggestion - 投资组合建议
逻辑: 本地Python优化算法 (免费)
输出: data/portfolio/
"""
import os
import json
import math
import random
from datetime import datetime, timedelta
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# 默认组合参数
DEFAULT_PORTFOLIO_PARAMS = {
    'max_stocks': 8,           # 最多8只
    'min_stocks': 3,           # 最少3只
    'max_single_weight': 0.25, # 单只最大权重 25%
    'min_single_weight': 0.05, # 单只最小权重 5%
    'risk_free_rate': 0.03,    # 无风险利率 3%
    'stop_loss': 0.08,         # 止损线 8%
    'take_profit': 0.20,       # 止盈线 20%
}


def load_factor_data(date_str=None):
    """加载因子数据"""
    data_dir = Path(__file__).parent.parent / "data" / "factor"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"factor_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"factor_{yesterday.strftime('%Y%m%d')}.json"
    
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def load_risk_data(date_str=None):
    """加载风控数据"""
    data_dir = Path(__file__).parent.parent / "data" / "risk"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"risk_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"risk_{yesterday.strftime('%Y%m%d')}.json"
    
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


def calculate_sharpe_ratio(factor_score, risk_data, risk_free_rate=0.03):
    """计算夏普比率 (简化版)"""
    risk = risk_data.get('risk_score', 0)
    
    # 假设收益与因子得分成正比，风险与风险得分成正比
    expected_return = factor_score * 0.3  # 假设
    risk_penalty = risk * 0.2
    
    sharpe = (expected_return - risk_free_rate - risk_penalty) / (risk + 0.1)
    
    return round(sharpe, 3)


def filter_by_risk(risk_data, max_risk_score=0.3):
    """根据风险过滤股票"""
    filtered = []
    
    for symbol, risk in risk_data.get('stocks', {}).items():
        # 排除有严重问题的股票
        if risk.get('issues'):
            logger.info(f"  ❌ {symbol}: 有风险问题，排除")
            continue
        
        # 排除高风险
        if risk.get('risk_score', 0) > max_risk_score:
            logger.info(f"  ❌ {symbol}: 风险分数过高，排除")
            continue
        
        filtered.append(symbol)
    
    return filtered


def optimize_weights(factor_data, risk_data, event_data, candidates):
    """优化权重分配"""
    if not candidates:
        return {}
    
    # 计算每个候选股票的得分
    stock_scores = {}
    
    for symbol in candidates:
        factor = factor_data.get('stocks', {}).get(symbol, {})
        risk = risk_data.get('stocks', {}).get(symbol, {})
        event = event_data.get('stocks', {}).get(symbol, {})
        
        factor_score = factor.get('comprehensive_score', 0.5)
        risk_penalty = risk.get('risk_score', 0) * 0.3
        event_bonus = event.get('impact_score', 0) * 0.2
        
        final_score = factor_score - risk_penalty + event_bonus
        
        # 计算夏普比率
        sharpe = calculate_sharpe_ratio(factor_score, risk)
        
        stock_scores[symbol] = {
            'factor_score': factor_score,
            'risk_penalty': risk_penalty,
            'event_bonus': event_bonus,
            'final_score': final_score,
            'sharpe_ratio': sharpe,
            'issues': risk.get('issues', []),
            'warnings': risk.get('warnings', [])
        }
    
    # 按得分排序
    sorted_stocks = sorted(stock_scores.items(), key=lambda x: x[1]['final_score'], reverse=True)
    
    # 选择前N只
    max_stocks = DEFAULT_PORTFOLIO_PARAMS['max_stocks']
    selected = sorted_stocks[:max_stocks]
    
    # 权重分配 (使用-score 加权)
    weights = {}
    total_score = sum(s[1]['final_score'] for s in selected)
    
    for symbol, data in selected:
        base_weight = data['final_score'] / total_score if total_score > 0 else 1 / len(selected)
        
        # 调整权重范围
        weight = max(
            DEFAULT_PORTFOLIO_PARAMS['min_single_weight'],
            min(DEFAULT_PORTFOLIO_PARAMS['max_single_weight'], base_weight)
        )
        weights[symbol] = round(weight, 3)
    
    # 归一化
    total_weight = sum(weights.values())
    if total_weight > 0:
        weights = {k: round(v / total_weight, 3) for k, v in weights.items()}
    
    return weights


def calculate_stop_loss_take_profit(market_data, symbol):
    """计算止损止盈点位"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if not data:
        return {'stop_loss': 0, 'take_profit': 0}
    
    try:
        # 最新价格
        latest_price = float(data[-1].get('close', 0))
        
        # 止损: 下跌 8%
        stop_loss = round(latest_price * (1 - DEFAULT_PORTFOLIO_PARAMS['stop_loss']), 2)
        
        # 止盈: 上涨 20%
        take_profit = round(latest_price * (1 + DEFAULT_PORTFOLIO_PARAMS['take_profit']), 2)
        
        return {
            'current_price': latest_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'stop_loss_pct': DEFAULT_PORTFOLIO_PARAMS['stop_loss'] * 100,
            'take_profit_pct': DEFAULT_PORTFOLIO_PARAMS['take_profit'] * 100
        }
    except:
        return {'stop_loss': 0, 'take_profit': 0}


def suggest_rebalance(old_weights, new_weights):
    """建议调仓"""
    changes = []
    
    all_stocks = set(old_weights.keys()) | set(new_weights.keys())
    
    for symbol in all_stocks:
        old_w = old_weights.get(symbol, 0)
        new_w = new_weights.get(symbol, 0)
        change = new_w - old_w
        
        if abs(change) > 0.01:  # 1% 以上变动
            action = '买入' if change > 0 else '卖出'
            changes.append({
                'symbol': symbol,
                'action': action,
                'old_weight': old_w,
                'new_weight': new_w,
                'change': round(change, 3)
            })
    
    return sorted(changes, key=lambda x: abs(x['change']), reverse=True)


def load_market_data(date_str=None):
    """加载市场数据"""
    data_dir = Path(__file__).parent.parent / "data" / "market"
    
    # 如果没有指定日期，优先尝试今天，其次昨天
    if date_str is None:
        today = datetime.now().strftime('%Y%m%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
        
        # 尝试今天
        file_path = data_dir / f"market_{today}.json"
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # 尝试昨天
        file_path = data_dir / f"market_{yesterday}.json"
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        return {}
    
    file_path = data_dir / f"market_{date_str}.json"
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def run(config):
    """主函数"""
    logger.info("开始生成投资组合建议...")
    
    output_dir = Path(__file__).parent.parent / "data" / "portfolio"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载数据
    factor_data = load_factor_data()
    risk_data = load_risk_data()
    event_data = load_event_data()
    market_data = load_market_data()
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'params': DEFAULT_PORTFOLIO_PARAMS,
        'market_status': event_data.get('market_event', {}),
        'portfolio': {}
    }
    
    # 过滤风险股票
    candidates = filter_by_risk(risk_data)
    logger.info(f"  📊 风险过滤后剩余 {len(candidates)} 只候选")
    
    if len(candidates) < DEFAULT_PORTFOLIO_PARAMS['min_stocks']:
        logger.warning(f"  ⚠️ 候选股票不足，使用全部股票")
        candidates = stock_pool
    
    # 优化权重
    weights = optimize_weights(factor_data, risk_data, event_data, candidates)
    
    # 生成组合详情
    portfolio_details = []
    for symbol in weights:
        factor = factor_data.get('stocks', {}).get(symbol, {})
        risk = risk_data.get('stocks', {}).get(symbol, {})
        
        price_info = calculate_stop_loss_take_profit(market_data, symbol)
        
        portfolio_details.append({
            'symbol': symbol,
            'weight': weights[symbol],
            'factor_score': factor.get('comprehensive_score', 0),
            'risk_level': 'high' if risk.get('risk_score', 0) > 0.2 else 'medium' if risk.get('risk_score', 0) > 0.1 else 'low',
            'stop_loss': price_info.get('stop_loss', 0),
            'take_profit': price_info.get('take_profit', 0),
            'issues': risk.get('issues', []),
            'warnings': risk.get('warnings', [])
        })
    
    # 按权重排序
    portfolio_details = sorted(portfolio_details, key=lambda x: x['weight'], reverse=True)
    results['portfolio']['holdings'] = portfolio_details
    results['portfolio']['weights'] = weights
    
    # 计算组合整体指标
    results['portfolio']['summary'] = {
        'total_stocks': len(weights),
        'top_weight': max(weights.values()) if weights else 0,
        'avg_factor_score': sum(p['factor_score'] for p in portfolio_details) / len(portfolio_details) if portfolio_details else 0
    }
    
    # 调仓建议 (与前一交易日比较)
    yesterday_file = output_dir / f"portfolio_{(datetime.now() - __import__('datetime').timedelta(days=1)).strftime('%Y%m%d')}.json"
    if yesterday_file.exists():
        with open(yesterday_file, 'r', encoding='utf-8') as f:
            yesterday_data = json.load(f)
        old_weights = yesterday_data.get('portfolio', {}).get('weights', {})
        results['portfolio']['rebalance'] = suggest_rebalance(old_weights, weights)
    else:
        results['portfolio']['rebalance'] = []
    
    # 保存结果
    output_file = output_dir / f"portfolio_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"  ✅ 组合建议已保存: {len(weights)} 只股票")
    logger.info(f"  📊 组合总权重: {sum(weights.values()):.1%}")
    
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
