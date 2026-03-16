#!/usr/bin/env python3
"""
模块1: market-data-fetch - 行情数据抓取
数据源: Tushare Pro (付费)
输出: data/market/
"""
import os
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# 尝试导入 tushare
try:
    import tushare as ts
    TUSHARE_AVAILABLE = True
except ImportError:
    TUSHARE_AVAILABLE = False
    logger.warning("Tushare 未安装，将使用模拟数据")

# 尝试导入 akshare (备用/免费)
try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False


def get_pro_api(config):
    """获取Tushare Pro API"""
    if not TUSHARE_AVAILABLE:
        return None
    
    token = config.get('TUSHARE_TOKEN', os.environ.get('TUSHARE_TOKEN'))
    if not token:
        logger.warning("未配置 TUSHARE_TOKEN")
        return None
    
    pro = ts.pro_api(token)
    return pro


def fetch_daily_kline(pro, symbol='000001.SH', days=30):
    """获取日线数据"""
    try:
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y%m%d')
        
        # Tushare Pro API 使用 ts_code 参数
        df = pro.daily(ts_code=symbol, start_date=start_date, end_date=end_date)
        
        if df is not None and not df.empty:
            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'])
            return df
    except Exception as e:
        logger.error(f"获取日线失败 {symbol}: {e}")
    
    return None


def fetch_index_data(pro, index_code='000300.SH'):
    """获取指数数据"""
    try:
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
        df = pro.index_daily(symbol=index_code, start_date=start_date, end_date=end_date)
        if df is not None and not df.empty:
            df = df.sort_values('trade_date')
            df['trade_date'] = pd.to_datetime(df['trade_date'])
            return df
    except Exception as e:
        logger.error(f"获取指数失败 {index_code}: {e}")
    return None


def fetch_realtime_quote(symbols=None):
    """获取实时行情 (免费源)"""
    if symbols is None:
        symbols = ['000001', '600519', '600036', '000858', '601318']
    
    results = []
    
    # 使用 akshare 免费获取
    if AKSHARE_AVAILABLE:
        try:
            df = ak.stock_zh_a_spot_em()
            for symbol in symbols:
                row = df[df['代码'] == symbol]
                if not row.empty:
                    results.append({
                        'symbol': symbol,
                        'name': row.iloc[0]['名称'],
                        'price': float(row.iloc[0]['最新价']) if pd.notna(row.iloc[0]['最新价']) else 0,
                        'change_pct': float(row.iloc[0]['涨跌幅']) if pd.notna(row.iloc[0]['涨跌幅']) else 0,
                        'volume': float(row.iloc[0]['成交量']) if pd.notna(row.iloc[0]['成交量']) else 0,
                        'amount': float(row.iloc[0]['成交额']) if pd.notna(row.iloc[0]['成交额']) else 0,
                    })
        except Exception as e:
            logger.error(f"获取实时行情失败: {e}")
    
    return results


def run(config):
    """主函数"""
    logger.info("开始行情数据抓取...")
    
    output_dir = Path(__file__).parent.parent / "data" / "market"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'modules': {}
    }
    
    pro = get_pro_api(config)
    
    # 股票池配置
    stock_pool = config.get('stock_pool', [
        '000001.SH',  # 平安银行
        '600519.SH',  # 贵州茅台
        '600036.SH',  # 招商银行
        '000858.SZ',  # 五粮液
        '601318.SH',  # 中国平安
        '000333.SZ',  # 美的集团
        '600900.SH',  # 长江电力
        '601888.SH',  # 中国中免
    ])
    
    # 1. 获取个股日线
    daily_data = {}
    if pro:
        for symbol in stock_pool:
            df = fetch_daily_kline(pro, symbol)
            if df is not None and not df.empty:
                daily_data[symbol] = {
                    'records': len(df),
                    'latest': df.iloc[-1]['close'] if 'close' in df.columns else None,
                    'data': df.tail(5).to_dict('records')
                }
                logger.info(f"  ✅ {symbol}: {len(df)} 条日线数据")
    
    results['modules']['daily'] = daily_data
    
    # 2. 获取指数数据
    index_data = {}
    if pro:
        for idx in ['000300.SH', '000001.SH', '399006.SZ']:
            df = fetch_index_data(pro, idx)
            if df is not None and not df.empty:
                index_data[idx] = {
                    'records': len(df),
                    'latest': df.iloc[-1]['close'] if 'close' in df.columns else None,
                }
                logger.info(f"  ✅ 指数 {idx}: {len(df)} 条数据")
    
    results['modules']['index'] = index_data
    
    # 3. 获取实时行情 (免费)
    realtime = fetch_realtime_quote()
    results['modules']['realtime'] = realtime
    logger.info(f"  ✅ 实时行情: {len(realtime)} 只股票")
    
    # 保存结果
    output_file = output_dir / f"market_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    
    logger.info(f"行情数据已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
