#!/usr/bin/env python3
"""
模块3: news-sentiment-scan - 新闻舆情扫描
数据源: AKShare (免费) + 本地情感分析
输出: data/sentiment/
"""
import os
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# 尝试导入 akshare
try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False

# 尝试导入 textblob
try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    logger.warning("TextBlob 未安装，将使用简单情感分析")


def simple_sentiment(text):
    """简单情感分析 (当 TextBlob 不可用时)"""
    if not text:
        return 0
    
    positive_words = ['上涨', '增长', '盈利', '利好', '突破', '创新', '高', '升', '增', '赚']
    negative_words = ['下跌', '亏损', '利空', '风险', '违规', '调查', '低', '降', '赔', '跌']
    
    text = text.lower()
    pos_count = sum(1 for w in positive_words if w in text)
    neg_count = sum(1 for w in negative_words if w in text)
    
    if pos_count > neg_count:
        return min(1.0, pos_count / (pos_count + neg_count + 1))
    elif neg_count > pos_count:
        return max(-1.0, -neg_count / (pos_count + neg_count + 1))
    
    return 0


def analyze_sentiment(text):
    """情感分析"""
    if not text:
        return 0
    
    if TEXTBLOB_AVAILABLE:
        try:
            blob = TextBlob(text)
            return blob.sentiment.polarity
        except:
            pass
    
    return simple_sentiment(text)


def fetch_stock_news_akshare(symbols=None):
    """使用 AKShare 获取新闻"""
    news_list = []
    
    if symbols is None:
        symbols = ['000001', '600519', '600036']
    
    if AKSHARE_AVAILABLE:
        try:
            # 获取财经新闻
            df = ak.stock_news_em(symbol=symbols[0])
            if df is not None and not df.empty:
                for _, row in df.head(20).iterrows():
                    title = str(row.get('新闻标题', ''))
                    content = str(row.get('新闻内容', title))
                    date = row.get('发布日期', datetime.now().strftime('%Y-%m-%d'))
                    
                    sentiment = analyze_sentiment(title + ' ' + content[:200])
                    
                    news_list.append({
                        'title': title,
                        'content': content[:500],
                        'date': str(date),
                        'symbol': symbols[0],
                        'sentiment': round(sentiment, 3),
                        'source': 'eastmoney'
                    })
        except Exception as e:
            logger.error(f"获取新闻失败: {e}")
    
    return news_list


def fetch_stock_announcement(symbols=None):
    """获取个股公告"""
    announcements = []
    
    if symbols is None:
        symbols = ['000001', '600519']
    
    if AKSHARE_AVAILABLE:
        try:
            # 尝试获取公告
            for symbol in symbols[:3]:
                df = ak.stock_announcement(symbol=symbol, date='latest')
                if df is not None and not df.empty:
                    for _, row in df.head(5).iterrows():
                        announcements.append({
                            'title': str(row.get('公告标题', '')),
                            'date': str(row.get('公告日期', '')),
                            'symbol': symbol,
                            'type': str(row.get('公告类型', 'general')),
                            'sentiment': analyze_sentiment(str(row.get('公告标题', '')))
                        })
        except Exception as e:
            logger.error(f"获取公告失败: {e}")
    
    return announcements


def fetch_market_sentiment():
    """获取市场情绪指标"""
    sentiment_data = {}
    
    if AKSHARE_AVAILABLE:
        try:
            # 涨跌停数量
            df = ak.stock_zt_pool_em()
            if df is not None:
                sentiment_data['zt_count'] = len(df)
                logger.info(f"  ✅ 涨停数量: {len(df)}")
        except:
            sentiment_data['zt_count'] = 0
        
        try:
            # 资金流向
            df = ak.stock_market_fund_flow()
            if df is not None and not df.empty:
                sentiment_data['fund_flow'] = df.to_dict('records')[:5]
        except:
            pass
    
    return sentiment_data


def calculate_stock_sentiment(news_list):
    """计算个股情感得分"""
    if not news_list:
        return {}
    
    sentiment_by_stock = {}
    for news in news_list:
        symbol = news.get('symbol', 'unknown')
        if symbol not in sentiment_by_stock:
            sentiment_by_stock[symbol] = []
        sentiment_by_stock[symbol].append(news.get('sentiment', 0))
    
    # 计算平均情感
    result = {}
    for symbol, scores in sentiment_by_stock.items():
        result[symbol] = {
            'avg_sentiment': round(sum(scores) / len(scores), 3),
            'news_count': len(scores),
            'positive_count': sum(1 for s in scores if s > 0.1),
            'negative_count': sum(1 for s in scores if s < -0.1)
        }
    
    return result


def run(config):
    """主函数"""
    logger.info("开始新闻舆情扫描...")
    
    output_dir = Path(__file__).parent.parent / "data" / "sentiment"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'modules': {}
    }
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    # 提取股票代码
    symbols = [s.replace('.SH', '').replace('.SZ', '') for s in stock_pool]
    
    # 1. 新闻舆情
    news = fetch_stock_news_akshare(symbols)
    results['modules']['news'] = news
    logger.info(f"  ✅ 获取新闻 {len(news)} 条")
    
    # 2. 公告
    announcements = fetch_stock_announcement(symbols)
    results['modules']['announcements'] = announcements
    logger.info(f"  ✅ 获取公告 {len(announcements)} 条")
    
    # 3. 市场情绪
    market_sentiment = fetch_market_sentiment()
    results['modules']['market_sentiment'] = market_sentiment
    logger.info(f"  ✅ 市场情绪数据获取完成")
    
    # 4. 个股情感得分
    stock_sentiment = calculate_stock_sentiment(news)
    results['modules']['stock_sentiment'] = stock_sentiment
    
    # 保存结果
    output_file = output_dir / f"sentiment_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    
    logger.info(f"舆情数据已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
