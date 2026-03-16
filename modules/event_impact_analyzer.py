#!/usr/bin/env python3
"""
模块5: event-impact-analyzer - 事件冲击分析
逻辑: 本地Python计算 (免费)
输入: 新闻舆情 + 行情数据
输出: data/event/
"""
import os
import json
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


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


def analyze_news_impact(news_list, symbol):
    """分析新闻对个股的冲击"""
    if not news_list:
        return {'impact_score': 0, 'major_events': []}
    
    symbol_news = [n for n in news_list if n.get('symbol') == symbol or n.get('title', '').find(symbol[:6]) >= 0]
    
    if not symbol_news:
        return {'impact_score': 0, 'major_events': []}
    
    # 按情感分组
    positive = [n for n in symbol_news if n.get('sentiment', 0) > 0.2]
    negative = [n for n in symbol_news if n.get('sentiment', 0) < -0.2]
    neutral = [n for n in symbol_news if -0.2 <= n.get('sentiment', 0) <= 0.2]
    
    # 计算冲击得分 (-1 到 1)
    pos_weight = len(positive) * 0.3
    neg_weight = len(negative) * -0.5  # 负面新闻权重更高
    
    impact_score = max(-1, min(1, pos_weight + neg_weight))
    
    # 提取重大事件
    major_events = []
    for news in symbol_news[:5]:
        if abs(news.get('sentiment', 0)) > 0.3:
            major_events.append({
                'title': news.get('title', '')[:100],
                'sentiment': news.get('sentiment'),
                'date': news.get('date', '')
            })
    
    return {
        'impact_score': round(impact_score, 3),
        'major_events': major_events,
        'positive_count': len(positive),
        'negative_count': len(negative)
    }


def analyze_price_volatility(market_data, symbol):
    """分析价格波动性"""
    daily = market_data.get('modules', {}).get('daily', {})
    stock_data = daily.get(symbol, {})
    data = stock_data.get('data', [])
    
    if len(data) < 5:
        return {'volatility': 0.5, 'trend': 'neutral'}
    
    try:
        prices = [float(d.get('close', 0)) for d in data if d.get('close')]
        if len(prices) < 2:
            return {'volatility': 0.5, 'trend': 'neutral'}
        
        # 计算波动率 (标准差/均值)
        import statistics
        mean_price = statistics.mean(prices)
        std_price = statistics.stdev(prices) if len(prices) > 1 else 0
        volatility = std_price / mean_price if mean_price > 0 else 0
        
        # 判断趋势
        recent = prices[-3:] if len(prices) >= 3 else prices
        if len(recent) >= 2:
            if recent[-1] > recent[0]:
                trend = 'upward'
            elif recent[-1] < recent[0]:
                trend = 'downward'
            else:
                trend = 'neutral'
        else:
            trend = 'neutral'
        
        return {
            'volatility': round(volatility, 3),
            'trend': trend,
            'price_range': [min(prices), max(prices)]
        }
    except:
        return {'volatility': 0.5, 'trend': 'neutral'}


def calculate_event_impact_score(news_impact, price_volatility, factor_score):
    """计算综合事件冲击得分"""
    # 新闻冲击权重 40%
    news_score = news_impact.get('impact_score', 0) * 0.4
    
    # 波动性权重 30% (高波动可能是风险)
    volatility = price_volatility.get('volatility', 0.5)
    volatility_score = -abs(volatility - 0.3) * 0.3  # 偏离正常波动时扣分
    
    # 因子得分权重 30%
    factor = factor_score.get('comprehensive_score', 0.5) - 0.5
    
    total = news_score + volatility_score + factor * 0.3
    
    return round(max(-1, min(1, total)), 3)


def analyze_market_event(market_data):
    """分析市场级别事件"""
    market_sentiment = market_data.get('modules', {}).get('market_sentiment', {})
    
    zt_count = market_sentiment.get('zt_count', 0)
    
    # 市场情绪判断
    if zt_count > 100:
        market_status = 'overheated'
        risk_level = 'high'
    elif zt_count > 50:
        market_status = 'bullish'
        risk_level = 'medium'
    elif zt_count > 20:
        market_status = 'neutral'
        risk_level = 'low'
    else:
        market_status = 'cautious'
        risk_level = 'medium'
    
    return {
        'status': market_status,
        'risk_level': risk_level,
        'zt_count': zt_count
    }


def run(config):
    """主函数"""
    logger.info("开始事件冲击分析...")
    
    output_dir = Path(__file__).parent.parent / "data" / "event"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载数据
    sentiment_data = load_sentiment_data()
    market_data = load_market_data()
    factor_data = load_factor_data()
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'market_event': analyze_market_event(market_data),
        'stocks': {}
    }
    
    news_list = sentiment_data.get('modules', {}).get('news', [])
    
    for symbol in stock_pool:
        # 新闻冲击
        news_impact = analyze_news_impact(news_list, symbol)
        
        # 价格波动
        price_volatility = analyze_price_volatility(market_data, symbol)
        
        # 因子得分
        factor = factor_data.get('stocks', {}).get(symbol, {})
        
        # 综合冲击得分
        impact_score = calculate_event_impact_score(
            news_impact, 
            price_volatility, 
            factor
        )
        
        results['stocks'][symbol] = {
            'news_impact': news_impact,
            'price_volatility': price_volatility,
            'impact_score': impact_score
        }
        
        logger.info(f"  ✅ {symbol}: 冲击得分 {impact_score}")
    
    # 保存结果
    output_file = output_dir / f"event_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"事件冲击分析已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
