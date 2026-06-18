"""命令行界面模块。

提供体重记录管理、统计分析和智能体交互的命令行接口。
"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from datetime import datetime
from typing import Optional

from .data import DataStore
from .models import WeightRecord
from .analysis import WeightAnalyzer
from .llm import LLMClient
from .dialog import DialogManager
from .memory import MemoryManager
from .habit import HabitIntegrator

# 创建 Rich 控制台实例
console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="weight-analysis")
def cli() -> None:
    """体重变化分析智能体 - 记录、分析和可视化你的体重变化。"""
    pass


@cli.command()
@click.option("--weight", "-w", type=float, required=True, help="体重（kg）")
@click.option("--date", "-d", type=str, help="日期（格式：YYYY-MM-DD，默认今天）")
@click.option("--note", "-n", type=str, help="备注信息")
def add(weight: float, date: str, note: str) -> None:
    """添加体重记录。

    示例：
        weight-analysis add -w 75.5
        weight-analysis add -w 75.5 -d 2024-01-15 -n "运动后"
    """
    try:
        # 解析日期
        if date:
            record_date = datetime.strptime(date, "%Y-%m-%d")
        else:
            record_date = datetime.now()

        # 创建记录
        record = WeightRecord(
            date=record_date,
            weight=weight,
            note=note
        )

        # 保存记录
        store = DataStore()
        saved_record = store.save_record(record)

        # 显示成功信息
        console.print(Panel(
            f"[green]记录添加成功！[/green]\n"
            f"ID: {saved_record.id}\n"
            f"日期: {saved_record.date.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"体重: {saved_record.weight:.1f} kg\n"
            f"备注: {saved_record.note or '无'}",
            title="添加成功",
            border_style="green"
        ))

    except ValueError as e:
        console.print(f"[red]错误：{e}[/red]")
        raise click.Abort()


@cli.command()
@click.option("--start", "-s", type=str, help="开始日期（YYYY-MM-DD）")
@click.option("--end", "-e", type=str, help="结束日期（YYYY-MM-DD）")
@click.option("--limit", "-l", type=int, default=10, help="显示记录数量限制")
def list(start: str, end: str, limit: int) -> None:
    """列出体重记录。

    示例：
        weight-analysis list
        weight-analysis list -s 2024-01-01 -e 2024-01-31
        weight-analysis list -l 5
    """
    store = DataStore()

    # 解析日期范围
    start_date = None
    end_date = None

    if start:
        start_date = datetime.strptime(start, "%Y-%m-%d")
    if end:
        end_date = datetime.strptime(end, "%Y-%m-%d")

    # 获取记录
    records = store.get_records(start_date, end_date)

    if not records:
        console.print("[yellow]没有找到体重记录。[/yellow]")
        return

    # 按日期降序排列
    records.sort(key=lambda x: x.date, reverse=True)

    # 限制记录数量
    if limit and len(records) > limit:
        records = records[:limit]

    # 创建表格
    table = Table(title="体重记录")

    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("日期", style="magenta")
    table.add_column("体重 (kg)", style="green")
    table.add_column("备注", style="blue")

    for record in records:
        table.add_row(
            str(record.id)[:8] + "...",
            record.date.strftime("%Y-%m-%d %H:%M"),
            f"{record.weight:.1f}",
            record.note or ""
        )

    console.print(table)


@cli.command()
@click.option("--days", "-d", type=int, default=30, help="分析最近N天的数据")
def stats(days: int) -> None:
    """显示体重统计信息。

    示例：
        weight-analysis stats
        weight-analysis stats -d 7
    """
    store = DataStore()
    records = store.get_all_records()

    if not records:
        console.print("[yellow]没有找到体重记录。[/yellow]")
        return

    # 创建分析器
    analyzer = WeightAnalyzer(records)

    # 计算每日摘要
    daily_summaries = analyzer.calculate_daily_summary()

    if not daily_summaries:
        console.print("[yellow]没有足够的数据进行统计分析。[/yellow]")
        return

    # 计算月度统计
    monthly_stats = analyzer.calculate_monthly_stats()

    # 显示统计信息
    console.print(Panel(
        f"[bold]总记录数：{len(records)}[/bold]\n"
        f"日期范围：{records[0].date.strftime('%Y-%m-%d')}"
        f" 至 {records[-1].date.strftime('%Y-%m-%d')}",
        title="基本信息",
        border_style="blue"
    ))

    # 显示每日摘要
    if daily_summaries:
        console.print("\n[bold]每日摘要：[/bold]")
        table = Table()
        table.add_column("日期", style="magenta")
        table.add_column("平均体重", style="green")
        table.add_column("最低体重", style="cyan")
        table.add_column("最高体重", style="red")
        table.add_column("记录数", style="yellow")

        for summary in daily_summaries[-7:]:  # 显示最近7天
            table.add_row(
                summary.date.strftime("%Y-%m-%d"),
                f"{summary.avg_weight:.1f}",
                f"{summary.min_weight:.1f}",
                f"{summary.max_weight:.1f}",
                str(summary.record_count)
            )

        console.print(table)

    # 显示月度统计
    if monthly_stats:
        console.print("\n[bold]月度统计：[/bold]")
        for key, value in monthly_stats.items():
            if "_avg" in key:
                month = key.replace("_avg", "")
                avg = value
                min_val = monthly_stats.get(f"{month}_min", 0)
                max_val = monthly_stats.get(f"{month}_max", 0)
                count = monthly_stats.get(f"{month}_count", 0)
                console.print(
                    f"  {month}: 平均 {avg:.1f}kg, "
                    f"范围 {min_val:.1f}-{max_val:.1f}kg, "
                    f"记录 {count}条"
                )


@cli.command()
def chart() -> None:
    """显示体重变化图表（文本模式）。

    示例：
        weight-analysis chart
    """
    store = DataStore()
    records = store.get_all_records()

    if not records:
        console.print("[yellow]没有找到体重记录。[/yellow]")
        return

    # 按日期排序
    records.sort(key=lambda x: x.date)

    # 获取体重范围
    weights = [r.weight for r in records]
    min_weight = min(weights)
    max_weight = max(weights)
    weight_range = max_weight - min_weight

    if weight_range == 0:
        weight_range = 1  # 避免除零错误

    # 创建简单的文本图表
    console.print(Panel(
        "[bold]体重变化趋势[/bold]",
        border_style="blue"
    ))

    # 显示图表（简化版本）
    chart_height = 10
    for i in range(chart_height, 0, -1):
        threshold = min_weight + (weight_range * i / chart_height)
        line = f"{threshold:6.1f} |"

        for record in records[-30:]:  # 显示最近30天
            if record.weight >= threshold:
                line += " * "
            else:
                line += "   "

        console.print(line)

    # 显示X轴
    console.print("       +" + "---" * len(records[-30:]))

    # 显示日期标签
    date_labels = "        "
    for i, record in enumerate(records[-30:]):
        if i % 5 == 0:  # 每5天显示一个日期
            date_labels += record.date.strftime("%m-%d")
            date_labels += " " * (3 - len(record.date.strftime("%m-%d")))
    console.print(date_labels)


@cli.command()
def chat() -> None:
    """启动智能体交互式对话。

    与体重分析智能体进行对话，获取分析和建议。
    输入 'quit' 或 'exit' 退出对话。

    示例：
        weight-analysis chat
    """
    llm_client = LLMClient()
    dialog_manager = DialogManager(llm_client=llm_client)

    # 开始新会话
    session_id = dialog_manager.start_session()

    console.print(Panel(
        "[bold]体重分析智能体[/bold]\n\n"
        "你好！我是体重分析智能体，可以帮助你分析体重变化、\n"
        "提供健康建议。请输入你的问题，输入 'quit' 退出。",
        border_style="green"
    ))

    while True:
        try:
            # 获取用户输入
            user_input = console.input("[bold cyan]你: [/bold cyan]")

            # 检查退出命令
            if user_input.lower() in ("quit", "exit", "退出"):
                dialog_manager.end_session(session_id)
                console.print("[yellow]对话已结束。[/yellow]")
                break

            # 跳过空输入
            if not user_input.strip():
                continue

            # 处理消息
            with console.status("[bold green]思考中..."):
                response = dialog_manager.process_message(
                    session_id, user_input
                )

            # 显示回复
            console.print(f"\n[bold green]智能体:[/bold green] {response}\n")

        except KeyboardInterrupt:
            dialog_manager.end_session(session_id)
            console.print("\n[yellow]对话已结束。[/yellow]")
            break
        except ValueError as e:
            console.print(f"[red]错误：{e}[/red]")
            break


@cli.command()
@click.option(
    "--days", "-d", type=int, default=30, help="分析最近N天的数据"
)
def analyze(days: int) -> None:
    """获取智能分析建议。

    基于体重数据进行智能分析，生成个性化建议。

    示例：
        weight-analysis analyze
        weight-analysis analyze -d 60
    """
    store = DataStore()
    records = store.get_all_records()

    if not records:
        console.print("[yellow]没有找到体重记录。请先添加数据。[/yellow]")
        return

    # 筛选指定时间段的记录
    from datetime import timedelta

    cutoff_date = datetime.now() - timedelta(days=days)
    recent_records = [r for r in records if r.date >= cutoff_date]

    if not recent_records:
        console.print(f"[yellow]最近{days}天内没有体重记录。[/yellow]")
        return

    # 创建 LLM 客户端并分析
    llm_client = LLMClient()

    console.print(Panel(
        f"[bold]智能分析报告[/bold]\n"
        f"分析范围: 最近 {days} 天 ({len(recent_records)} 条记录)",
        border_style="blue"
    ))

    # 趋势分析
    with console.status("[bold green]正在分析体重趋势..."):
        trend_analysis = llm_client.analyze_weight_trend(recent_records)

    console.print("\n[bold]趋势分析:[/bold]")
    console.print(trend_analysis)

    # 生成建议
    with console.status("[bold green]正在生成建议..."):
        suggestions = llm_client.generate_suggestion(
            trend_analysis,
            context=f"用户有 {len(records)} 条历史体重记录",
        )

    console.print("\n[bold]个性化建议:[/bold]")
    console.print(suggestions)


@cli.command()
def gui() -> None:
    """启动桌面 GUI 程序。

    打开图形界面进行数据查看、图表展示和数据录入。

    示例：
        weight-analysis gui
    """
    try:
        from .gui import WeightGUI
        app = WeightGUI()
        app.run()
    except ImportError as e:
        console.print(f"[red]启动 GUI 失败: {e}[/red]")
        console.print(
            "[yellow]请确保已安装 matplotlib: "
            "pip install matplotlib[/yellow]"
        )
    except Exception as e:
        console.print(f"[red]GUI 程序错误: {e}[/red]")


@cli.command()
def habits() -> None:
    """查看习惯分析。

    分析习惯事件与体重变化的关联，显示习惯统计。

    示例：
        weight-analysis habits
    """
    store = DataStore()
    memory_manager = MemoryManager()
    integrator = HabitIntegrator(memory_manager, store)

    # 显示习惯统计
    habit_stats = memory_manager.analyze_habits()

    console.print(Panel(
        "[bold]习惯分析报告[/bold]",
        border_style="blue"
    ))

    if habit_stats.get("status"):
        console.print(f"[yellow]{habit_stats['status']}[/yellow]")
    else:
        console.print(f"总事件数: {habit_stats.get('total_events', 0)}")
        console.print(f"活跃天数: {habit_stats.get('active_days', 0)}")

        # 显示各类型事件统计
        for key, value in habit_stats.items():
            if key.endswith("_count"):
                event_type = key.replace("_count", "")
                console.print(f"  {event_type}: {value} 条")

    # 显示关联分析
    correlation = integrator.analyze_correlation()
    console.print("\n[bold]关联分析:[/bold]")
    if correlation.get("status"):
        console.print(f"  {correlation['status']}")
    else:
        console.print(
            f"  重叠日期数: {correlation.get('common_dates', 0)}"
        )
        for key, value in correlation.items():
            if key.startswith("habit_"):
                habit_type = key.replace("habit_", "")
                console.print(f"  {habit_type}: {value} 次")

    # 显示建议
    recommendations = integrator.get_recommendations()
    console.print("\n[bold]建议:[/bold]")
    for i, rec in enumerate(recommendations, 1):
        console.print(f"  {i}. {rec}")


@cli.command()
@click.option(
    "--limit", "-l", type=int, default=20, help="显示事件数量限制"
)
@click.option("--type", "-t", "event_type", type=str, help="按事件类型过滤")
def memory(limit: int, event_type: Optional[str]) -> None:
    """查看记忆历史。

    显示最近记录的事件历史。

    示例：
        weight-analysis memory
        weight-analysis memory -l 10
        weight-analysis memory -t exercise
    """
    memory_manager = MemoryManager()

    console.print(Panel(
        "[bold]记忆历史[/bold]",
        border_style="blue"
    ))

    # 获取事件列表
    events = memory_manager.get_recent_events(
        limit=limit, event_type=event_type
    )

    if not events:
        console.print("[yellow]暂无事件记录。[/yellow]")
        return

    # 创建表格
    table = Table(title=f"最近 {len(events)} 条事件")
    table.add_column("时间", style="magenta")
    table.add_column("类型", style="cyan")
    table.add_column("内容", style="green")

    for event in events:
        table.add_row(
            event.timestamp.strftime("%Y-%m-%d %H:%M"),
            event.event_type,
            event.content,
        )

    console.print(table)

    # 显示模式分析
    patterns = memory_manager.get_patterns()
    if patterns:
        console.print("\n[bold]事件模式:[/bold]")
        for pattern in patterns:
            console.print(
                f"  {pattern['type']}: {pattern['description']}"
            )


def main() -> None:
    """主入口函数。"""
    cli()


if __name__ == "__main__":
    main()
