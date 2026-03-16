# SKILL.md - A股智能投研分析系统

## 技能名称
investor-research

## 描述
A股智能量化投研分析系统，覆盖从数据抓取到组合建议、报告生成的全流程。仅需配置 Tushare Pro Token（2000积分/年），其余模块100%免费。

## 触发方式
- 手动触发: "运行投研分析"、"生成今日报告"
- 定时触发: 每日收盘后 (14:30)

## 核心功能

### 1. 行情数据抓取 (market-data-fetch)
- 数据源: Tushare Pro + AKShare 免费补充
- 内容: A股日线、复权、实时行情、指数数据
- 输出: data/market/

### 2. 基本面解析 (fundamentals-parser)
- 数据源: Tushare Pro
- 内容: 利润表、资产负债表、现金流量表、PE/PB/ROE
- 输出: data/fundamental/

### 3. 新闻舆情扫描 (news-sentiment-scan)
- 数据源: AKShare (免费)
- 内容: 财经新闻、公告、本地情感分析
- 输出: data/sentiment/

### 4. 因子评分引擎 (factor-score-engine)
- 逻辑: 本地Python计算
- 因子: 价值、成长、动量、质量、风险
- 输出: data/factor/

### 5. 事件冲击分析 (event-impact-analyzer)
- 逻辑: 本地Python计算
- 输入: 新闻舆情 + 行情数据
- 输出: data/event/

### 6. 风控护栏 (risk-guardrail)
- 逻辑: 本地Python计算
- 风控: 最大回撤、波动率、集中度、流动性
- 输出: data/risk/

### 7. 组合建议 (portfolio-suggestion)
- 逻辑: 本地Python优化算法
- 输出: 标的池、权重分配、调仓建议
- 输出: data/portfolio/

### 8. 报告生成 (report-generator)
- 工具: Markdown + WeasyPrint (PDF)
- 输出: reports/report_YYYYMMDD.pdf

## 运行命令

### 手动运行
```bash
cd ~/.openclaw/workspace/investor-research
python3 run.py
```

### 定时运行 (每日14:30)
配置 cron job:
```bash
openclaw cron add --name "A股投研报告" --schedule "30 14 * * *" --message "Execute: cd ~/.openclaw/workspace/investor-research && python3 run.py"
```

## 依赖安装
```bash
pip install tushare akshare pandas numpy textblob weasyprint
```

## 配置说明

### 配置文件
`config/config.json`:
- `TUSHARE_TOKEN`: 你的 Tushare Pro Token
- `stock_pool`: 关注的股票池 (8只)
- `portfolio`: 组合参数
- `risk`: 风控参数

### 成本
- 仅 Tushare Pro 付费 (约 200元/年)
- 其余全部免费

## 数据流
```
Tushare Pro + AKShare → 因子计算 → 风控校验 → 组合优化 → PDF报告
```
