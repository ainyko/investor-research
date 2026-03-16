#!/usr/bin/env python3
"""
模块2: fundamentals-parser - 基本面解析
数据源: Tushare Pro (付费)
输出: data/fundamental/
"""
import os
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

try:
    import tushare as ts
    TUSHARE_AVAILABLE = True
except ImportError:
    TUSHARE_AVAILABLE = False


def get_pro_api(config):
    """获取Tushare Pro API"""
    if not TUSHARE_AVAILABLE:
        return None
    
    token = config.get('TUSHARE_TOKEN', os.environ.get('TUSHARE_TOKEN'))
    if not token:
        return None
    
    return ts.pro_api(token)


def fetch_financial_data(pro, symbol, report_type='annual'):
    """获取财务数据"""
    results = {}
    
    try:
        # 利润表
        df_income = pro.income(ts_code=symbol, period=report_type)
        if df_income is not None and not df_income.empty:
            results['income'] = df_income.to_dict('records')
    except Exception as e:
        logger.error(f"获取利润表失败 {symbol}: {e}")
    
    try:
        # 资产负债表
        df_balance = pro.balancesheet(ts_code=symbol, period=report_type)
        if df_balance is not None and not df_balance.empty:
            results['balance'] = df_balance.to_dict('records')
    except Exception as e:
        logger.error(f"获取资产负债表失败 {symbol}: {e}")
    
    try:
        # 现金流量表
        df_cashflow = pro.cashflow(ts_code=symbol, period=report_type)
        if df_cashflow is not None and not df_cashflow.empty:
            results['cashflow'] = df_cashflow.to_dict('records')
    except Exception as e:
        logger.error(f"获取现金流量表失败 {symbol}: {e}")
    
    return results


def fetch_indicator(pro, symbol):
    """获取财务指标"""
    try:
        df = pro.fina_indicator(ts_code=symbol)
        if df is not None and not df.empty:
            return df.tail(4).to_dict('records')  # 最近4个季度
    except Exception as e:
        logger.error(f"获取财务指标失败 {symbol}: {e}")
    return []


def fetch_valuation(pro, symbol):
    """获取估值指标"""
    try:
        df = pro.daily_basic(ts_code=symbol, fields='ts_code,trade_date,pe,pb,ps,total_mv,circ_mv')
        if df is not None and not df.empty:
            return df.tail(1).to_dict('records')
    except Exception as e:
        logger.error(f"获取估值失败 {symbol}: {e}")
    return []


def calculate_derived_metrics(financial_data, indicator_data):
    """计算衍生指标"""
    metrics = {}
    
    if indicator_data:
        latest = indicator_data[0] if indicator_data else {}
        
        # 盈利能力
        metrics['roe'] = latest.get('roe', 0)  # ROE
        metrics['gross_margin'] = latest.get('grossprofit_margin', 0)  # 毛利率
        metrics['net_margin'] = latest.get('netprofit_margin', 0)  # 净利率
        
        # 估值
        metrics['pe'] = latest.get('pe', 0)
        metrics['pb'] = latest.get('pb', 0)
        
        # 成长性
        metrics['revenue_growth'] = latest.get('revenue_year_on_year', 0)
        metrics['profit_growth'] = latest.get('profit_year_on_year', 0)
        
        # 风险
        metrics['debt_ratio'] = latest.get('debt_to_assets', 0)  # 资产负债率
        metrics['current_ratio'] = latest.get('current_ratio', 0)  # 流动比率
    
    return metrics


def run(config):
    """主函数"""
    logger.info("开始基本面数据解析...")
    
    output_dir = Path(__file__).parent.parent / "data" / "fundamental"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'stocks': {}
    }
    
    pro = get_pro_api(config)
    
    stock_pool = config.get('stock_pool', [
        '000001.SZ', '600519.SH', '600036.SH', '000858.SZ', 
        '601318.SH', '000333.SZ', '600900.SH', '601888.SH'
    ])
    
    for symbol in stock_pool:
        stock_data = {'symbol': symbol}
        
        if pro:
            # 财务数据
            financial = fetch_financial_data(pro, symbol)
            if financial:
                stock_data['financial'] = financial
                logger.info(f"  ✅ {symbol}: 财务数据获取成功")
            
            # 财务指标
            indicator = fetch_indicator(pro, symbol)
            if indicator:
                stock_data['indicator'] = indicator
            
            # 估值数据
            valuation = fetch_valuation(pro, symbol)
            if valuation:
                stock_data['valuation'] = valuation
            
            # 计算衍生指标
            derived = calculate_derived_metrics(financial, indicator)
            stock_data['derived'] = derived
        
        results['stocks'][symbol] = stock_data
    
    # 保存结果
    output_file = output_dir / f"fundamental_{datetime.now().strftime('%Y%m%d')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    
    logger.info(f"基本面数据已保存: {output_file}")
    return str(output_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
