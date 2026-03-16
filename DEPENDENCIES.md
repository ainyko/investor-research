# 依赖清单 - A股智能投研分析系统

## Python 依赖

### 必需
```
tushare>=1.4.0      # 付费数据源 (2000积分/年)
akshare>=1.12.0     # 免费数据源
pandas>=2.0.0       # 数据处理
numpy>=1.24.0       # 数值计算
```

### 可选 (增强功能)
```
textblob>=0.17.0    # 情感分析
weasyprint>=60.0    # PDF生成 (需要安装GTK)
```

## 安装命令

```bash
# 核心依赖
pip install tushare akshare pandas numpy

# 增强功能 (可选)
pip install textblob
pip install weasyprint  # 需要先安装 GTK3
```

## 系统依赖 (Linux)

### For WeasyPrint
```bash
# Ubuntu/Debian
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info

# CentOS/RHEL
sudo yum install cairo pango gdk-pixbuf2 libffi-devel
```

## 配置文件

### Tushare Token
在 `config/config.json` 中设置:
```json
{
  "TUSHARE_TOKEN": "your_token_here"
}
```

获取 Token: https://tushare.pro

## 成本

| 项目 | 成本 |
|------|------|
| Tushare Pro (2000积分) | ~200元/年 |
| AKShare | 免费 |
| 其他 Python 库 | 免费 |
| **总计** | **~200元/年** |

## 目录结构

```
investor-research/
├── main.py                    # 主入口
├── run.py                     # 快速运行
├── config/
│   └── config.json            # 配置文件
├── modules/
│   ├── market_data_fetch.py   # 行情抓取
│   ├── fundamentals_parser.py # 基本面解析
│   ├── news_sentiment_scan.py # 舆情扫描
│   ├── factor_score_engine.py # 因子评分
│   ├── event_impact_analyzer.py# 事件分析
│   ├── risk_guardrail.py      # 风控护栏
│   ├── portfolio_suggestion.py# 组合建议
│   └── report_generator.py    # 报告生成
├── data/
│   ├── market/                # 行情数据
│   ├── fundamental/           # 基本面数据
│   ├── sentiment/             # 舆情数据
│   ├── factor/                # 因子数据
│   ├── event/                 # 事件数据
│   ├── risk/                  # 风控数据
│   └── portfolio/             # 组合数据
└── reports/                   # 输出报告
```

## 运行测试

```bash
cd ~/.openclaw/workspace/investor-research
python3 run.py
```

首次运行需要配置 Tushare Token。
