#!/usr/bin/env python3
"""
模块8: report-generator - 分析报告生成
工具: Markdown + PDF
输出: reports/
"""
import os
import json
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# 尝试导入 PDF 生成库
try:
    from weasyprint import HTML
    WEASYPRINT_AVAILABLE = True
except ImportError:
    WEASYPRINT_AVAILABLE = False
    logger.warning("WeasyPrint 未安装，将只生成 Markdown")


def load_all_data(date_str=None):
    """加载所有数据"""
    if date_str is None:
        date_str = datetime.now().strftime('%Y%m%d')
    
    base_dir = Path(__file__).parent.parent / "data"
    
    data = {}
    
    # market
    market_file = base_dir / "market" / f"market_{date_str}.json"
    if not market_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        market_file = base_dir / "market" / f"market_{yesterday.strftime('%Y%m%d')}.json"
    
    if market_file.exists():
        with open(market_file, 'r', encoding='utf-8') as f:
            data['market'] = json.load(f)
    else:
        data['market'] = {}
    
    # fundamental
    fund_file = base_dir / "fundamental" / f"fundamental_{date_str}.json"
    if not fund_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        fund_file = base_dir / "fundamental" / f"fundamental_{yesterday.strftime('%Y%m%d')}.json"
    
    if fund_file.exists():
        with open(fund_file, 'r', encoding='utf-8') as f:
            data['fundamental'] = json.load(f)
    else:
        data['fundamental'] = {}
    
    # sentiment
    senti_file = base_dir / "sentiment" / f"sentiment_{date_str}.json"
    if not senti_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        senti_file = base_dir / "sentiment" / f"sentiment_{yesterday.strftime('%Y%m%d')}.json"
    
    if senti_file.exists():
        with open(senti_file, 'r', encoding='utf-8') as f:
            data['sentiment'] = json.load(f)
    else:
        data['sentiment'] = {}
    
    # factor
    factor_file = base_dir / "factor" / f"factor_{date_str}.json"
    if not factor_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        factor_file = base_dir / "factor" / f"factor_{yesterday.strftime('%Y%m%d')}.json"
    
    if factor_file.exists():
        with open(factor_file, 'r', encoding='utf-8') as f:
            data['factor'] = json.load(f)
    else:
        data['factor'] = {}
    
    # risk
    risk_file = base_dir / "risk" / f"risk_{date_str}.json"
    if not risk_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        risk_file = base_dir / "risk" / f"risk_{yesterday.strftime('%Y%m%d')}.json"
    
    if risk_file.exists():
        with open(risk_file, 'r', encoding='utf-8') as f:
            data['risk'] = json.load(f)
    else:
        data['risk'] = {}
    
    # portfolio
    portfolio_file = base_dir / "portfolio" / f"portfolio_{date_str}.json"
    if not portfolio_file.exists():
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        portfolio_file = base_dir / "portfolio" / f"portfolio_{yesterday.strftime('%Y%m%d')}.json"
    
    if portfolio_file.exists():
        with open(portfolio_file, 'r', encoding='utf-8') as f:
            data['portfolio'] = json.load(f)
    else:
        data['portfolio'] = {}
    
    return data


def generate_header():
    """生成报告头部"""
    now = datetime.now()
    return f"""# A股智能投研分析报告

**生成时间**: {now.strftime('%Y-%m-%d %H:%M:%S')}  
**分析周期**: 最近30个交易日  
**数据来源**: Tushare Pro (付费), AKShare (免费)

---

"""


def generate_market_section(data):
    """生成市场概况"""
    market = data.get('market', {}).get('modules', {})
    realtime = market.get('realtime', [])
    
    content = "## 📈 市场行情概况\n\n"
    
    if realtime:
        content += "| 股票代码 | 股票名称 | 最新价 | 涨跌幅 | 成交额 |\n"
        content += "|---------|---------|--------|--------|--------|\n"
        
        for stock in realtime[:8]:
            price = stock.get('price', 0)
            change = stock.get('change_pct', 0)
            amount = stock.get('amount', 0)
            amount_str = f"{amount/100000000:.2f}亿" if amount > 0 else "-"
            
            content += f"| {stock.get('symbol', '')} | {stock.get('name', '')} | {price:.2f} | {change:+.2f}% | {amount_str} |\n"
    
    content += "\n"
    return content


def generate_factor_section(data, stock_names=None):
    """生成因子评分"""
    if stock_names is None:
        stock_names = {}
    factor = data.get('factor', {})
    ranking = factor.get('ranking', {})
    
    content = "## 🎯 因子评分排名\n\n"
    
    if ranking:
        content += "| 排名 | 股票代码 | 股票名称 | 综合得分 | 价值 | 成长 | 动量 | 质量 | 风险 |\n"
        content += "|------|---------|---------|---------|------|------|------|------|------|\n"
        
        for symbol, info in sorted(ranking.items(), key=lambda x: x[1]['rank'])[:8]:
            f = info.get('factors', {})
            name = stock_names.get(symbol, '-')
            content += f"| {info['rank']} | {symbol} | {name} | {info['score']:.3f} | {f.get('value', 0):.2f} | {f.get('growth', 0):.2f} | {f.get('momentum', 0):.2f} | {f.get('quality', 0):.2f} | {f.get('risk', 0):.2f} |\n"
    
    content += "\n"
    return content


def generate_portfolio_section(data, stock_names=None):
    """生成组合建议"""
    if stock_names is None:
        stock_names = {}
    portfolio = data.get('portfolio', {}).get('portfolio', {})
    holdings = portfolio.get('holdings', [])
    rebalance = portfolio.get('rebalance', [])
    
    content = "## 💼 投资组合建议\n\n"
    
    if holdings:
        content += "### 当前持仓\n\n"
        content += "| 股票代码 | 股票名称 | 权重 | 因子得分 | 风险等级 | 止损价 | 止盈价 |\n"
        content += "|---------|---------|------|---------|---------|--------|--------|\n"
        
        for h in holdings:
            name = stock_names.get(h['symbol'], '-')
            content += f"| {h['symbol']} | {name} | {h['weight']:.1%} | {h['factor_score']:.3f} | {h['risk_level']} | {h.get('stop_loss', '-')} | {h.get('take_profit', '-')} |\n"
    
    if rebalance:
        content += "\n### 调仓建议\n\n"
        content += "| 股票代码 | 股票名称 | 操作 | 原权重 | 新权重 | 变动 |\n"
        content += "|---------|---------|------|-------|-------|------|\n"
        
        for r in rebalance:
            name = stock_names.get(r['symbol'], '-')
            content += f"| {r['symbol']} | {name} | {r['action']} | {r['old_weight']:.1%} | {r['new_weight']:.1%} | {r['change']:+.1%} |\n"
    
    content += "\n"
    return content


def generate_risk_section(data):
    """生成风控建议"""
    risk = data.get('risk', {})
    alerts = risk.get('alerts', [])
    
    content = "## ⚠️ 风控预警\n\n"
    
    if alerts:
        for alert in alerts:
            level = alert.get('level', '')
            emoji = '🔴' if level == 'critical' else '🟡' if level == 'high' else '⚪'
            content += f"- {emoji} {alert.get('message', '')}\n"
    else:
        content += "✅ 当前无风控预警\n"
    
    content += "\n"
    return content


def generate_footer():
    """生成报告尾部"""
    return f"""
---

**免责声明**: 本报告仅供参考，不构成投资建议。投资者据此操作，风险自担。

*本报告由 A股智能投研分析系统 自动生成*
"""


def markdown_to_html(markdown_content):
    """简单的 Markdown 转 HTML"""
    import re
    
    html = markdown_content
    
    # 标题
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    
    # 表格
    lines = html.split('\n')
    in_table = False
    new_lines = []
    
    for line in lines:
        if line.startswith('|') and not in_table:
            in_table = True
            new_lines.append('<table>')
        elif in_table and not line.startswith('|'):
            in_table = False
            new_lines.append('</table>')
        
        new_lines.append(line)
    
    html = '\n'.join(new_lines)
    
    # 粗体
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    
    # 换行
    html = html.replace('\n\n', '</p><p>')
    html = f'<p>{html}</p>'
    
    return html


def generate_markdown(config, data, stock_names=None):
    """生成 Markdown 报告"""
    if stock_names is None:
        stock_names = {}
    content = generate_header()
    content += generate_market_section(data)
    content += generate_factor_section(data, stock_names)
    content += generate_portfolio_section(data, stock_names)
    content += generate_risk_section(data)
    content += generate_footer()
    
    return content


def generate_pdf(markdown_content, output_path):
    """生成 PDF 报告"""
    if not WEASYPRINT_AVAILABLE:
        logger.warning("WeasyPrint 未安装，无法生成 PDF")
        return False
    
    try:
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: "SimSun", "Microsoft YaHei", sans-serif; padding: 40px; }}
                h1 {{ color: #1a1a1a; border-bottom: 2px solid #0066cc; padding-bottom: 10px; }}
                h2 {{ color: #333; margin-top: 30px; }}
                h3 {{ color: #666; }}
                table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: center; }}
                th {{ background-color: #f5f5f5; }}
                strong {{ color: #0066cc; }}
            </style>
        </head>
        <body>
            {markdown_to_html(markdown_content)}
        </body>
        </html>
        """
        
        HTML(string=html_content).write_pdf(output_path)
        return True
    except Exception as e:
        logger.error(f"生成PDF失败: {e}")
        return False


def run(config, all_results=None, stock_names=None):
    """主函数
    config: 配置字典，可包含 stock_names
    all_results: 所有模块的运行结果
    stock_names: 股票代码到名称的映射 dict
    """
    # 如果没有传入 stock_names，尝试从 config 获取
    if stock_names is None:
        stock_names = config.get('stock_names', {})
    logger.info("开始生成分析报告...")
    
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    # 加载数据
    date_str = datetime.now().strftime('%Y%m%d')
    data = load_all_data(date_str)
    
    # 生成 Markdown
    markdown_content = generate_markdown(config, data, stock_names)
    
    # 保存 Markdown
    md_file = reports_dir / f"report_{date_str}.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    logger.info(f"  ✅ Markdown 报告已保存: {md_file}")
    
    # 生成 PDF
    if WEASYPRINT_AVAILABLE:
        pdf_file = reports_dir / f"report_{date_str}.pdf"
        if generate_pdf(markdown_content, str(pdf_file)):
            logger.info(f"  ✅ PDF 报告已保存: {pdf_file}")
            return str(pdf_file)
    
    return str(md_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run({})
