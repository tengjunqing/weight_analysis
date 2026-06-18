"""报告生成模块。

提供 Markdown 格式的体重分析报告生成功能，
支持周报、月报、习惯报告和进度报告。
"""

from datetime import datetime, timedelta
from typing import List

from .analysis import WeightAnalyzer
from .data import DataStore
from .habit import HabitIntegrator
from .memory import MemoryManager


class ReportGenerator:
    """报告生成器。

    基于体重数据、习惯数据和记忆数据生成各类分析报告，
    输出为 Markdown 格式。
    """

    def __init__(
        self,
        data_store: DataStore,
        memory_manager: MemoryManager,
        habit_integrator: HabitIntegrator,
    ):
        """初始化报告生成器。

        Args:
            data_store: 数据存储实例
            memory_manager: 记忆管理器实例
            habit_integrator: 习惯融合器实例
        """
        self.data_store = data_store
        self.memory_manager = memory_manager
        self.habit_integrator = habit_integrator

    def generate_weekly_report(self) -> str:
        """生成周报。

        包含最近一周的体重变化、趋势分析和习惯执行情况。

        Returns:
            Markdown 格式的周报文本
        """
        records = self.data_store.get_all_records()
        now = datetime.now()
        week_ago = now - timedelta(days=7)

        # 筛选最近一周的记录
        weekly_records = [r for r in records if r.date >= week_ago]

        lines: List[str] = [
            "# 体重分析周报",
            "",
            f"**报告日期**: {now.strftime('%Y-%m-%d')}",
            f"**统计周期**: {week_ago.strftime('%Y-%m-%d')}"
            f" 至 {now.strftime('%Y-%m-%d')}",
            "",
        ]

        # 体重数据部分
        lines.append("## 体重数据")
        lines.append("")

        if weekly_records:
            weekly_records.sort(key=lambda x: x.date)
            weights = [r.weight for r in weekly_records]
            change = weights[-1] - weights[0]
            avg_weight = sum(weights) / len(weights)

            lines.append("| 指标 | 数值 |")
            lines.append("|------|------|")
            lines.append(f"| 记录次数 | {len(weekly_records)} |")
            lines.append(f"| 最新体重 | {weights[-1]:.1f} kg |")
            lines.append(f"| 周平均体重 | {avg_weight:.1f} kg |")
            lines.append(f"| 最高体重 | {max(weights):.1f} kg |")
            lines.append(f"| 最低体重 | {min(weights):.1f} kg |")
            lines.append(f"| 周变化 | {change:+.1f} kg |")
            lines.append("")

            # 每日记录明细
            lines.append("### 每日记录")
            lines.append("")
            lines.append("| 日期 | 体重 (kg) | 变化 |")
            lines.append("|------|-----------|------|")
            prev = None
            for r in weekly_records:
                date_str = r.date.strftime("%Y-%m-%d")
                day_change = f"{r.weight - prev:+.1f}" if prev is not None else "-"
                lines.append(f"| {date_str} | {r.weight:.1f} | {day_change} |")
                prev = r.weight
            lines.append("")
        else:
            lines.append("本周暂无体重记录。")
            lines.append("")

        # 习惯执行部分
        lines.append("## 习惯执行")
        lines.append("")

        daily_habits = self.habit_integrator.track_daily_habits(days=7)
        if daily_habits:
            total_events = sum(
                sum(d.values()) for d in daily_habits.values()
            )
            lines.append(f"- 记录天数: {len(daily_habits)}")
            lines.append(f"- 事件总数: {total_events}")
            lines.append("")

            # 习惯评分
            score = self.habit_integrator.score_habits(days=7)
            lines.append("### 习惯评分")
            lines.append("")
            lines.append(f"- 总分: **{score['total_score']}** ({score['grade']})")
            lines.append(f"- 连续性: {score['continuity_score']}")
            lines.append(f"- 多样性: {score['diversity_score']}")
            lines.append(f"- 频率: {score['frequency_score']}")
            lines.append(f"- 评语: {score['comment']}")
            lines.append("")
        else:
            lines.append("本周暂无习惯记录。")
            lines.append("")

        # 建议部分
        lines.append("## 本周建议")
        lines.append("")
        suggestions = self.habit_integrator.get_recommendations()
        for i, s in enumerate(suggestions, 1):
            lines.append(f"{i}. {s}")
        lines.append("")

        lines.append("---")
        lines.append("*报告由体重变化分析智能体自动生成*")

        return "\n".join(lines)

    def generate_monthly_report(self) -> str:
        """生成月报。

        包含最近一个月的体重趋势、月度统计和长期模式分析。

        Returns:
            Markdown 格式的月报文本
        """
        records = self.data_store.get_all_records()
        now = datetime.now()
        month_ago = now - timedelta(days=30)

        # 筛选最近一月的记录
        monthly_records = [r for r in records if r.date >= month_ago]

        lines: List[str] = [
            "# 体重分析月报",
            "",
            f"**报告日期**: {now.strftime('%Y-%m-%d')}",
            f"**统计周期**: {month_ago.strftime('%Y-%m-%d')}"
            f" 至 {now.strftime('%Y-%m-%d')}",
            "",
        ]

        # 体重统计部分
        lines.append("## 月度体重统计")
        lines.append("")

        if monthly_records:
            monthly_records.sort(key=lambda x: x.date)
            weights = [r.weight for r in monthly_records]
            change = weights[-1] - weights[0]
            avg_weight = sum(weights) / len(weights)

            lines.append("| 指标 | 数值 |")
            lines.append("|------|------|")
            lines.append(f"| 记录次数 | {len(monthly_records)} |")
            lines.append(f"| 起始体重 | {weights[0]:.1f} kg |")
            lines.append(f"| 最新体重 | {weights[-1]:.1f} kg |")
            lines.append(f"| 月平均体重 | {avg_weight:.1f} kg |")
            lines.append(f"| 最高体重 | {max(weights):.1f} kg |")
            lines.append(f"| 最低体重 | {min(weights):.1f} kg |")
            lines.append(f"| 月变化 | {change:+.1f} kg |")
            lines.append(f"| 体重波动 | {max(weights) - min(weights):.1f} kg |")
            lines.append("")

            # 周趋势
            analyzer = WeightAnalyzer(monthly_records)
            weekly_trends = analyzer.calculate_weekly_trend()
            if weekly_trends:
                lines.append("### 周趋势")
                lines.append("")
                lines.append("| 周起始 | 平均体重 | 变化 | 趋势 |")
                lines.append("|--------|----------|------|------|")
                for trend in weekly_trends:
                    lines.append(
                        f"| {trend.week_start.strftime('%Y-%m-%d')} "
                        f"| {trend.avg_weight:.1f} "
                        f"| {trend.weight_change:+.1f} "
                        f"| {trend.trend} |"
                    )
                lines.append("")
        else:
            lines.append("本月暂无体重记录。")
            lines.append("")

        # 记忆长期模式
        lines.append("## 长期行为模式")
        lines.append("")

        patterns = self.memory_manager.analyze_long_term_patterns(days=30)
        if patterns.get("status"):
            lines.append(f"{patterns['status']}")
        else:
            lines.append(f"- 总事件数: {patterns['total_events']}")
            lines.append(f"- 活跃天数: {patterns['active_days']}")
            lines.append(f"- 日均事件: {patterns['avg_events_per_day']}")
            lines.append(f"- 最长连续天数: {patterns['max_consecutive_days']}")
            lines.append(f"- 最活跃类型: {patterns['most_active_type']}")
            lines.append(f"- 活动高峰时段: {patterns['peak_hour']}时")
            lines.append("")

        # 习惯建议
        lines.append("## 月度建议")
        lines.append("")
        suggestions = self.habit_integrator.generate_habit_suggestions(days=30)
        for i, s in enumerate(suggestions, 1):
            lines.append(f"{i}. {s}")
        lines.append("")

        lines.append("---")
        lines.append("*报告由体重变化分析智能体自动生成*")

        return "\n".join(lines)

    def generate_habit_report(self) -> str:
        """生成习惯报告。

        聚焦于习惯执行情况的详细分析报告。

        Returns:
            Markdown 格式的习惯报告文本
        """
        now = datetime.now()
        lines: List[str] = [
            "# 习惯分析报告",
            "",
            f"**报告日期**: {now.strftime('%Y-%m-%d')}",
            "",
        ]

        # 习惯评分
        lines.append("## 习惯评分")
        lines.append("")

        score_7 = self.habit_integrator.score_habits(days=7)
        score_30 = self.habit_integrator.score_habits(days=30)

        lines.append("| 周期 | 总分 | 等级 | 连续性 | 多样性 | 频率 |")
        lines.append("|------|------|------|--------|--------|------|")
        lines.append(
            f"| 最近7天 | {score_7['total_score']} "
            f"| {score_7['grade']} "
            f"| {score_7['continuity_score']} "
            f"| {score_7['diversity_score']} "
            f"| {score_7['frequency_score']} |"
        )
        lines.append(
            f"| 最近30天 | {score_30['total_score']} "
            f"| {score_30['grade']} "
            f"| {score_30['continuity_score']} "
            f"| {score_30['diversity_score']} "
            f"| {score_30['frequency_score']} |"
        )
        lines.append("")

        lines.append(f"**7天评语**: {score_7['comment']}")
        lines.append(f"**30天评语**: {score_30['comment']}")
        lines.append("")

        # 习惯与体重关联
        lines.append("## 习惯与体重关联")
        lines.append("")

        correlation = self.habit_integrator.analyze_correlation()
        if correlation.get("status"):
            lines.append(f"{correlation['status']}")
        else:
            lines.append(f"- 重叠日期数: {correlation.get('common_dates', 0)}")
            for key, value in correlation.items():
                if key.startswith("habit_"):
                    habit_type = key.replace("habit_", "")
                    lines.append(f"- {habit_type}: {value} 次")
        lines.append("")

        # 每日执行图表
        lines.append("## 最近7天习惯执行")
        lines.append("")
        chart = self.habit_integrator.visualize_habit_chart(days=7)
        lines.append("```")
        lines.append(chart)
        lines.append("```")
        lines.append("")

        # 习惯建议
        lines.append("## 习惯改进建议")
        lines.append("")
        suggestions = self.habit_integrator.generate_habit_suggestions(days=30)
        for i, s in enumerate(suggestions, 1):
            lines.append(f"{i}. {s}")
        lines.append("")

        lines.append("---")
        lines.append("*报告由体重变化分析智能体自动生成*")

        return "\n".join(lines)

    def generate_progress_report(
        self, goal_weight: float
    ) -> str:
        """生成目标进度报告。

        追踪朝向目标体重的进展情况。

        Args:
            goal_weight: 目标体重（kg）

        Returns:
            Markdown 格式的进度报告文本
        """
        now = datetime.now()
        analyzer = WeightAnalyzer(self.data_store.get_all_records())

        lines: List[str] = [
            "# 目标进度报告",
            "",
            f"**报告日期**: {now.strftime('%Y-%m-%d')}",
            f"**目标体重**: {goal_weight:.1f} kg",
            "",
        ]

        # 目标进度
        lines.append("## 进度概览")
        lines.append("")

        progress = analyzer.calculate_goal_progress(goal_weight)
        if progress:
            current = progress["current_weight"]
            start = progress["start_weight"]
            total_change = progress["total_change"]
            progress_pct = progress["progress_percent"]

            lines.append("| 指标 | 数值 |")
            lines.append("|------|------|")
            lines.append(f"| 起始体重 | {start:.1f} kg |")
            lines.append(f"| 当前体重 | {current:.1f} kg |")
            lines.append(f"| 目标体重 | {goal_weight:.1f} kg |")
            lines.append(f"| 已变化 | {total_change:+.1f} kg |")
            lines.append(
                f"| 距目标 | {abs(current - goal_weight):.1f} kg |"
            )
            lines.append(f"| 完成度 | {progress_pct:.1f}% |")
            lines.append("")

            # 进度条（文本）
            bar_width = 30
            filled = min(int(abs(progress_pct) / 100 * bar_width), bar_width)
            bar = "#" * filled + "-" * (bar_width - filled)
            lines.append(f"进度: [{bar}] {progress_pct:.1f}%")
            lines.append("")

            # 预估完成时间
            records = sorted(
                self.data_store.get_all_records(), key=lambda x: x.date
            )
            if len(records) >= 2 and total_change != 0:
                days_elapsed = (records[-1].date - records[0].date).days
                if days_elapsed > 0:
                    rate = total_change / days_elapsed  # 每天变化率
                    remaining = current - goal_weight
                    if rate != 0:
                        days_remaining = abs(remaining / rate)
                        est_date = now + timedelta(days=days_remaining)
                        lines.append(
                            f"**预估完成日期**: "
                            f"{est_date.strftime('%Y-%m-%d')} "
                            f"(约 {days_remaining:.0f} 天后)"
                        )
                        lines.append("")
        else:
            lines.append("暂无足够数据计算进度。")
            lines.append("")

        # 周趋势
        lines.append("## 趋势分析")
        lines.append("")

        trends = analyzer.calculate_weekly_trend()
        if trends:
            lines.append("| 周 | 平均体重 | 变化 | 趋势 |")
            lines.append("|-----|----------|------|------|")
            for trend in trends[-4:]:  # 最近4周
                lines.append(
                    f"| {trend.week_start.strftime('%m-%d')} "
                    f"| {trend.avg_weight:.1f} "
                    f"| {trend.weight_change:+.1f} "
                    f"| {trend.trend} |"
                )
            lines.append("")
        else:
            lines.append("暂无趋势数据。")
            lines.append("")

        # 建议
        lines.append("## 达标建议")
        lines.append("")
        suggestions = self.habit_integrator.get_recommendations()
        for i, s in enumerate(suggestions, 1):
            lines.append(f"{i}. {s}")
        lines.append("")

        lines.append("---")
        lines.append("*报告由体重变化分析智能体自动生成*")

        return "\n".join(lines)
