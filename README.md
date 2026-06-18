# 体重变化分析智能体

个人体重数据追踪与可视化分析工具，通过 AI 赋能，从"记录工具"进化为"体重管理智能体"。

## 项目简介

本项目用于记录和分析个人体重变化趋势，通过数据可视化帮助用户更好地了解自己的体重变化规律。

## 功能特性

- 体重数据记录与管理
- 体重变化趋势图表展示
- 数据统计分析
- 命令行界面操作

## 项目结构

```
weight-analysis/
├── weight_analysis/           # 主模块目录
│   ├── __init__.py           # 模块初始化
│   ├── models.py             # 数据模型定义
│   ├── data.py               # 数据存储模块
│   ├── analysis.py           # 分析模块
│   ├── llm.py                # LLM 集成模块
│   ├── dialog.py             # 对话管理模块
│   ├── memory.py             # 记忆模块
│   ├── habit.py              # 习惯融合模块
│   ├── report.py             # 报告生成模块
│   ├── notification.py       # 通知模块
│   └── cli.py                # 命令行界面
├── tests/                    # 测试目录
│   ├── __init__.py
│   ├── test_models.py        # 模型测试
│   ├── test_data.py          # 数据存储测试
│   ├── test_llm.py           # LLM 模块测试
│   ├── test_dialog.py        # 对话管理测试
│   ├── test_memory.py        # 记忆模块测试
│   ├── test_habit.py         # 习惯模块测试
│   └── test_report.py        # 报告生成测试
├── pyproject.toml            # 项目配置文件
├── README.md                 # 项目说明文档
└── .gitignore                # Git 忽略配置
```

## 环境要求

- Python 3.8+
- pip 包管理器

## 快速启动

### 1. 克隆项目

```bash
git clone <repository-url>
cd weight-analysis
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
# 安装项目及开发依赖
pip install -e ".[dev]"
```

### 4. 验证安装

```bash
# 运行测试确保安装正确
pytest tests/ -v

# 检查代码质量
ruff check weight_analysis/ tests/
mypy weight_analysis/
```

## 功能使用指南

### 基础功能（P0 阶段）

#### 添加体重记录

```bash
# 基本添加
weight-analysis add -w 75.5

# 指定日期和备注
weight-analysis add -w 75.5 -d 2024-01-15 -n "运动后"
```

#### 查看体重记录

```bash
# 查看所有记录
weight-analysis list

# 按日期范围查看
weight-analysis list -s 2024-01-01 -e 2024-01-31

# 限制显示数量
weight-analysis list -l 5
```

#### 查看统计信息

```bash
# 查看默认统计
weight-analysis stats

# 查看最近 7 天统计
weight-analysis stats -d 7

# 设置目标体重
weight-analysis stats --target 70.0
```

#### 查看体重变化图表

```bash
# 生成图表
weight-analysis chart

# 指定时间周期
weight-analysis chart -p week
weight-analysis chart -p month
```

### 智能体功能（P1 阶段）

#### 交互式对话

```bash
# 启动智能体对话
weight-analysis chat
```

在对话中，您可以：
- 询问体重变化趋势
- 获取健康建议
- 了解习惯与体重的关系

#### 智能分析

```bash
# 获取智能分析建议
weight-analysis analyze
```

#### 习惯分析

```bash
# 查看习惯分析报告
weight-analysis habits
```

#### 记忆历史

```bash
# 查看记忆事件历史
weight-analysis memory
weight-analysis memory -t 饮食
weight-analysis memory -d 30
```

### 报告生成功能（P2 阶段）

报告生成功能已集成在 CLI 中，可通过以下方式使用：

```python
from weight_analysis.report import ReportGenerator
from weight_analysis.analysis import WeightAnalyzer
from weight_analysis.data import DataStore
from weight_analysis.memory import MemoryManager

# 初始化组件
data_store = DataStore()
analyzer = WeightAnalyzer(data_store)
memory_manager = MemoryManager(data_store)
report_generator = ReportGenerator(analyzer, memory_manager)

# 生成周报
from datetime import date
week_start = date(2024, 1, 1)
report = report_generator.generate_weekly_report(week_start)
print(report)
```

## 开发指南

### 代码质量检查

```bash
# 运行所有质量检查
ruff check weight_analysis/ tests/    # 代码风格检查
mypy weight_analysis/                 # 类型检查
pytest tests/ -v                      # 运行测试
```

### 项目配置

项目使用 `pyproject.toml` 进行配置：

- **ruff**: 代码风格检查，line-length=88
- **mypy**: 类型检查，strict 模式
- **pytest**: 测试配置，testpaths=["tests"]

### 添加新功能

1. 在 `weight_analysis/` 目录下创建新模块
2. 在 `tests/` 目录下添加对应测试
3. 更新 `cli.py` 添加命令行接口
4. 运行质量检查确保代码质量
5. 提交代码

## 项目架构

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI 命令行界面                          │
│  (add, list, stats, chart, chat, analyze, habits, memory)   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    智能体核心功能层                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │  LLM     │  │  Dialog  │  │  Memory  │  │  Habit   │    │
│  │  集成    │  │  管理    │  │  模块    │  │  融合    │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    数据分析与报告层                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │ Analysis │  │  Report  │  │  Data    │  │  Models  │    │
│  │ 分析     │  │  报告    │  │  存储    │  │  模型    │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## 许可证

本项目仅供个人使用。
