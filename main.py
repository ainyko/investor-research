#!/usr/bin/env python3
"""
A股智能投研分析系统 - 主入口
按顺序执行8个核心模块
"""
import os
import sys
import json
import logging
import re
from datetime import datetime
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/openclaw/investor-research.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 基础路径配置
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CONFIG_DIR = BASE_DIR / "config"
# 股票池文件在 workspace-investor/docs 目录
DOCS_DIR = (BASE_DIR / ".." / "docs").resolve()

# 确保目录存在
for d in ['market', 'fundamental', 'sentiment', 'factor', 'event', 'risk', 'portfolio']:
    (DATA_DIR / d).mkdir(parents=True, exist_ok=True)


def load_stock_pool_from_md():
    """从股票池.md自动提取股票代码和名称"""
    stock_pool_file = DOCS_DIR / "股票池.md"
    if not stock_pool_file.exists():
        logger.warning(f"股票池文件不存在: {stock_pool_file}")
        return [], {}
    
    stocks = []
    stock_names = {}  # 代码 -> 名称映射
    
    with open(stock_pool_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 匹配表格行: | 股票名称 | 股票代码 | ...
    # 股票代码: 6位数字 + .SH/.SZ/.HK 或 5位数字 + .HK
    code_pattern = r'(\d{6}\.(?:SH|SZ|HK)|\d{5}\.HK)'
    name_pattern = r'\|\s*([^|\n]+?)\s*\|\s*(\d{6}\.(?:SH|SZ|HK)|\d{5}\.HK)\s*\|'
    
    # 提取 股票名称 -> 股票代码 的映射
    for match in re.finditer(name_pattern, content):
        name = match.group(1).strip()
        code = match.group(2).strip()
        if code not in stock_names:
            stock_names[code] = name
    
    # 匹配所有股票代码
    codes = re.findall(code_pattern, content)
    
    # 去重保持顺序
    seen = set()
    for code in codes:
        if code not in seen:
            seen.add(code)
            stocks.append(code)
    
    logger.info(f"📋 从股票池.md加载了 {len(stocks)} 只股票")
    return stocks, stock_names


def load_config():
    """加载配置"""
    config_path = CONFIG_DIR / "config.json"
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # 自动从股票池.md更新stock_pool
        md_stocks, stock_names = load_stock_pool_from_md()
        if md_stocks:
            config['stock_pool'] = md_stocks
            config['stock_names'] = stock_names  # 保存股票名称映射
            logger.info(f"✅ stock_pool 已自动更新为 {len(md_stocks)} 只股票")
        
        return config
    return {}


def run_module(module_name, module_func):
    """运行单个模块"""
    logger.info(f"=" * 50)
    logger.info(f"开始执行模块: {module_name}")
    logger.info(f"=" * 50)
    try:
        start_time = datetime.now()
        result = module_func()
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"✅ 模块 {module_name} 执行完成，耗时 {elapsed:.2f}秒")
        return result
    except Exception as e:
        logger.error(f"❌ 模块 {module_name} 执行失败: {str(e)}")
        raise


def main():
    """主函数 - 按顺序执行8个模块"""
    logger.info("🚀 A股智能投研分析系统启动")
    logger.info(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    config = load_config()
    results = {}
    
    # ========== 模块1: 行情数据抓取 ==========
    def market_data_fetch():
        from modules.market_data_fetch import run as run_market
        return run_market(config)
    results['market'] = run_module("行情数据抓取 (market-data-fetch)", market_data_fetch)
    
    # ========== 模块2: 基本面解析 ==========
    def fundamentals_parser():
        from modules.fundamentals_parser import run as run_fundamental
        return run_fundamental(config)
    results['fundamental'] = run_module("基本面解析 (fundamentals-parser)", fundamentals_parser)
    
    # ========== 模块3: 新闻舆情扫描 ==========
    def news_sentiment_scan():
        from modules.news_sentiment_scan import run as run_sentiment
        return run_sentiment(config)
    results['sentiment'] = run_module("新闻舆情扫描 (news-sentiment-scan)", news_sentiment_scan)
    
    # ========== 模块4: 因子评分引擎 ==========
    def factor_score_engine():
        from modules.factor_score_engine import run as run_factor
        return run_factor(config)
    results['factor'] = run_module("因子评分引擎 (factor-score-engine)", factor_score_engine)
    
    # ========== 模块5: 事件冲击分析 ==========
    def event_impact_analyzer():
        from modules.event_impact_analyzer import run as run_event
        return run_event(config)
    results['event'] = run_module("事件冲击分析 (event-impact-analyzer)", event_impact_analyzer)
    
    # ========== 模块6: 风控护栏 ==========
    def risk_guardrail():
        from modules.risk_guardrail import run as run_risk
        return run_risk(config)
    results['risk'] = run_module("风控护栏 (risk-guardrail)", risk_guardrail)
    
    # ========== 模块7: 组合建议 ==========
    def portfolio_suggestion():
        from modules.portfolio_suggestion import run as run_portfolio
        return run_portfolio(config)
    results['portfolio'] = run_module("投资组合建议 (portfolio-suggestion)", portfolio_suggestion)
    
    # ========== 模块8: 报告生成 ==========
    def report_generator():
        from modules.report_generator import run as run_report
        return run_report(config, results)
    results['report'] = run_module("分析报告生成 (report-generator)", report_generator)
    
    # 汇总结果
    logger.info("=" * 50)
    logger.info("✅ 所有模块执行完成!")
    logger.info(f"报告路径: {results['report']}")
    logger.info("=" * 50)
    
    return results


if __name__ == "__main__":
    main()
