# Workflow: A股智能投研分析系统

## 工作流名称
investor-research-workflow

## 描述
完整的 A股智能投研分析工作流，按顺序执行8个核心模块，生成投资组合建议和 PDF 分析报告。

## 触发条件
- 定时: 每日 14:30 (收盘后)
- 手动: 用户请求 "运行投研分析"

## 步骤

### Step 1: 行情数据抓取
```bash
cd ~/.openclaw/workspace/investor-research
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.market_data_fetch import run
run({})
"
```
**输出**: data/market/market_YYYYMMDD.json

### Step 2: 基本面解析
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.fundamentals_parser import run
run({})
"
```
**输出**: data/fundamental/fundamental_YYYYMMDD.json

### Step 3: 新闻舆情扫描
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.news_sentiment_scan import run
run({})
"
```
**输出**: data/sentiment/sentiment_YYYYMMDD.json

### Step 4: 因子评分引擎
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.factor_score_engine import run
run({})
"
```
**输出**: data/factor/factor_YYYYMMDD.json

### Step 5: 事件冲击分析
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.event_impact_analyzer import run
run({})
"
```
**输出**: data/event/event_YYYYMMDD.json

### Step 6: 风控护栏
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.risk_guardrail import run
run({})
"
```
**输出**: data/risk/risk_YYYYMMDD.json

### Step 7: 投资组合建议
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.portfolio_suggestion import run
run({})
"
```
**输出**: data/portfolio/portfolio_YYYYMMDD.json

### Step 8: 报告生成
```bash
python3 -c "
import sys
sys.path.insert(0, '.')
from modules.report_generator import run
run({}, None)
"
```
**输出**: reports/report_YYYYMMDD.pdf

## 成功条件
- 所有8个模块执行成功
- 生成 PDF 报告文件

## 通知
- 执行完成后发送报告摘要到用户
