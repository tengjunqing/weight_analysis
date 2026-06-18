"""命令行界面模块。"""

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from datetime import datetime

from .data import DataStore
from .models import WeightRecord
from .analysis import WeightAnalyzer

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
        f"日期范围：{records[0].date.strftime('%Y-%m-%d')} 至 {records[-1].date.strftime('%Y-%m-%d')}",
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


def main() -> None:
    """主入口函数。"""
    cli()


if __name__ == "__main__":
    main()
