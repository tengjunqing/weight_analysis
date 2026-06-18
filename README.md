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
│   └── cli.py                # 命令行界面
├── tests/                    # 测试目录
│   ├── __init__.py
│   ├── test_models.py        # 模型测试
│   └── test_data.py          # 数据存储测试
├── pyproject.toml            # 项目配置文件
├── run_checks.py             # 质量检查脚本
├── run_checks.bat            # Windows 批处理脚本
├── README.md                 # 项目说明文档
└── .gitignore                # Git 忽略配置
```

## 安装与使用

### 安装依赖

```bash
pip install -e ".[dev]"
```

### 命令行使用

```bash
# 添加体重记录
weight-analysis add -w 75.5
weight-analysis add -w 75.5 -d 2024-01-15 -n "运动后"

# 查看体重记录
weight-analysis list
weight-analysis list -s 2024-01-01 -e 2024-01-31
weight-analysis list -l 5

# 查看统计信息
weight-analysis stats
weight-analysis stats -d 7

# 查看体重变化图表
weight-analysis chart
```

### 质量检查

```bash
# 运行所有质量检查
python run_checks.py

# 或在 Windows 上双击运行
run_checks.bat

# 或单独运行各个检查
ruff check weight_analysis/ tests/
mypy weight_analysis/
pytest tests/ -v
```

## 开发计划

详细的开发计划和产品设计文档请参考项目中的相关文档。

## 许可证

本项目仅供个人使用。
