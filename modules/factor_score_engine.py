#!/usr/bin/env python3
"""
模块4: factor-score-engine - 因子评分引擎
逻辑: 本地Python计算 (免费)
因子: 价值、成长、动量、质量、风险
输出: data/factor/
"""
import os
import json
import math
from datetime import datetime
from pathlib import Path
import logging
import json

logger = logging.getLogger(__name__)


def load_market_data(date_str=None):
    """加载市场数据"""
    data_dir = Path(__file__).parent.parent / "data" / "market"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"market_{date_str}.json"
    if not file_path.exists():
        # 尝试前一天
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


def load_sentiment_data(date_str=None):
    """加载舆情数据"""
    data_dir = Path(__file__).parent.parent / "data" / "sentiment"
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    file_path = data_dir / f"sentiment_{date_str}.json"
    if not file_path.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        file_path = data_dir / f"sentiment_{yesterday.strftime('%Y%m%d')}.json"
    
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def normalize(value, min_val, max_val):
    """归一化到 0-1"""
    if max_val == min_val:
        return 0.5
    return max(0, min(1, (value - min_val) / (max_val - min_val)))


def calculate_value_factor(stock_data):
    """价值因子: PE, PB 越低越好"""
    derived = stock_data.get('derived', {})
    pe = derived.get('pe', 0) or 0
    pb = derived.get('pb', 0) or 0
    
    # PE: 0-50 正常范围，越低越好
    pe_score = 1 - normalize(pe, 0, 50) if pe > 0 else 0.5
    
    # PB: 0-10 正常范围，越低越好
    pb_score = 1 - normalize(pb, 0, 10) if pb > 0 else 0.5
    
    return round((pe_score + pb_score) / 2, 3)


def calculate_growth_factor(stock_data):
    """成长因子: 营收/利润增长率"""
    derived = stock_data.get('derived', {})
    revenue_growth = derived.get('revenue_growth', 0) or 0
    profit_growth = derived.get('profit_growth', 0) or 0
    
    # 增长率越高越好，-50% 到 100% 范围
    revenue_score = normalize(revenue_growth, -50, 100)
    profit_score = normalize(profit_growth, -50, 100)
    
    return round((revenue_score + profit_score) / 2, 3)


def calculate_momentum_factor(market_data, symbol):
    """动量因子: 近期涨跌幅"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if len(data) < 5:
        return 0.5
    
    # 计算近5日涨幅
    try:
        prices = [float(d.get('close', 0)) for d in data if d.get('close')]
        if len(prices) >= 2:
            momentum = (prices[-1] / prices[0] - 1) * 100
            # -20% 到 20% 范围
            return round(normalize(momentum, -20, 20), 3)
    except:
        pass
    
    return 0.5


def calculate_quality_factor(stock_data):
    """质量因子: ROE, 毛利率"""
    derived = stock_data.get('derived', {})
    roe = derived.get('roe', 0) or 0
    gross_margin = derived.get('gross_margin', 0) or 0
    
    # ROE: 0-30% 正常范围
    roe_score = normalize(roe, 0, 30)
    
    # 毛利率: 0-70% 正常范围
    margin_score = normalize(gross_margin, 0, 70)
    
    return round((roe_score + margin_score) / 2, 3)


def calculate_risk_factor(stock_data, sentiment_data):
    """风险因子: 资产负债率, 舆情负面"""
    derived = stock_data.get('derived', {})
    debt_ratio = derived.get('debt_ratio', 0) or 0
    
    # 资产负债率: 越低越好，0-80%
    debt_score = 1 - normalize(debt_ratio, 0, 80)
    
    # 舆情风险
    stock_sentiment = sentiment_data.get('modules', {}).get('stock_sentiment', {})
    symbol_key = stock_data.get('symbol', '')
    stock_senti = stock_sentiment.get(symbol_key, {})
    negative_count = stock_senti.get('negative_count', 0)
    
    # 负面新闻越多，风险越高
    risk_score = min(1.0, negative_count / 5)
    
    return round((debt_score + (1 - risk_score)) / 2, 3)


def calculate_comprehensive_score(factors):
    """计算综合得分"""
    # 权重配置
    weights = {
        'value': 0.20,
        'growth': 0.25,
        'momentum': 0.15,
        'quality': 0.25,
        'risk': 0.15
    }
    
    total = sum(factors.get(k, 0.5) * weights[k] for k in weights)
    return round(total, 3)


def rank_stocks(stock_scores):
    """排序并生成排名"""
    sorted_stocks = sorted(
        stock_scores.items(), 
        key=lambda x: x[1]['comprehensive_score'], 
        reverse=True
    )
    
    ranks = {}
    for i, (symbol, data) in enumerate(sorted_stocks, 1):
        ranks[symbol] = {
            'rank': i,
            'score': data['comprehensive_score'],
            'factors': data['factors']
        }
    
    return ranks


def run(config):
    """主函数"""
    logger.info("开始因子评分计算...")
    
    output_dir = Path(__file__).parent.parent / "data" / "factor"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载数据
    market_data = load_market_data()
    fundamental_data = load_fundamental_data()
    sentiment_data = load_sentiment_data()
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'stocks': {}
    }
    
    # 计算每个股票的因子得分
    for symbol in stock_pool:
        # 基本面数据
        fundamental = fundamental_data.get('stocks', {}).get(symbol, {})
        
        if not fundamental:
            logger.warning(f"  ⚠️ {symbol}: 无基本面数据")
            continue
        
        # 计算各因子
        factors = {
            'value': calculate_value_factor(fundamental),
            'growth': calculate_growth_factor(fundamental),
            'momentum': calculate_momentum_factor(market_data, symbol),
            'quality': calculate_quality_factor(fundamental),
            'risk': calculate_risk_factor(fundamental, sentiment_data)
        }
        
        # 综合得分
        comprehensive = calculate_comprehensive_score(factors)
        
        results['stocks'][symbol] = {
            'factors': factors,
            'comprehensive_score': comprehensive
        }
        
        logger.info(f"  ✅ {symbol}: 综合得分 {comprehensive}")
    
    # 排名
    results['ranking'] = rank_stocks(results['stocks'])
    
    # 保存结果
    output_file = output_dir / f"factor_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"因子评分已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
