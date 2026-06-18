"""体重分析模块。"""

from datetime import datetime, date, timedelta
from typing import List, Dict
from collections import defaultdict

from .models import WeightRecord, DailySummary, WeeklyTrend


class WeightAnalyzer:
    """体重分析器类。"""

    def __init__(self, records: List[WeightRecord]):
        """初始化分析器。

        Args:
            records: 体重记录列表
        """
        self.records = records

    def calculate_daily_summary(self) -> List[DailySummary]:
        """计算每日体重摘要。

        Returns:
            每日摘要列表
        """
        # 按日期分组
        daily_records: Dict[date, List[float]] = defaultdict(list)
        for record in self.records:
            record_date = record.date.date()
            daily_records[record_date].append(record.weight)

        # 计算每日摘要
        summaries = []
        for record_date, weights in daily_records.items():
            summary = DailySummary(
                date=record_date,
                avg_weight=sum(weights) / len(weights),
                min_weight=min(weights),
                max_weight=max(weights),
                record_count=len(weights)
            )
            summaries.append(summary)

        # 按日期排序
        summaries.sort(key=lambda x: x.date)
        return summaries

    def calculate_weekly_trend(self) -> List[WeeklyTrend]:
        """计算每周体重趋势。

        Returns:
            每周趋势列表
        """
        # 计算每日摘要
        daily_summaries = self.calculate_daily_summary()
        if not daily_summaries:
            return []

        # 按周分组
        weekly_data: Dict[date, List[DailySummary]] = defaultdict(list)
        for summary in daily_summaries:
            # 获取该日期所在周的周一
            week_start = summary.date - timedelta(days=summary.date.weekday())
            weekly_data[week_start].append(summary)

        # 计算每周趋势
        trends = []
        previous_avg = None
        for week_start in sorted(weekly_data.keys()):
            week_summaries = weekly_data[week_start]
            weights = []
            for summary in week_summaries:
                weights.extend([summary.avg_weight] * summary.record_count)

            if weights:
                avg_weight = sum(weights) / len(weights)

                # 计算相对上周的变化
                if previous_avg is not None:
                    weight_change = avg_weight - previous_avg
                    # 判断趋势（变化小于0.5kg视为稳定）
                    if weight_change > 0.5:
                        trend = "上升"
                    elif weight_change < -0.5:
                        trend = "下降"
                    else:
                        trend = "稳定"
                else:
                    weight_change = 0.0
                    trend = "稳定"

                trend_data = WeeklyTrend(
                    week_start=week_start,
                    avg_weight=avg_weight,
                    weight_change=weight_change,
                    trend=trend
                )
                trends.append(trend_data)
                previous_avg = avg_weight

        return trends

    def calculate_monthly_stats(self) -> Dict[str, float]:
        """计算月度统计信息。

        Returns:
            包含月度统计数据的字典
        """
        if not self.records:
            return {}

        # 按月份分组
        monthly_records: Dict[str, List[float]] = defaultdict(list)
        for record in self.records:
            month_key = record.date.strftime("%Y-%m")
            monthly_records[month_key].append(record.weight)

        # 计算月度统计
        stats = {}
        for month_key, weights in monthly_records.items():
            stats[f"{month_key}_avg"] = sum(weights) / len(weights)
            stats[f"{month_key}_min"] = min(weights)
            stats[f"{month_key}_max"] = max(weights)
            stats[f"{month_key}_count"] = len(weights)

        return stats

    def calculate_goal_progress(self, goal_weight: float) -> Dict[str, float]:
        """计算目标进度。

        Args:
            goal_weight: 目标体重

        Returns:
            包含目标进度信息的字典
        """
        if not self.records:
            return {}

        # 获取最新记录
        latest_record = max(self.records, key=lambda x: x.date)
        current_weight = latest_record.weight

        # 获取第一个记录
        first_record = min(self.records, key=lambda x: x.date)
        start_weight = first_record.weight

        # 计算进度
        total_change = current_weight - start_weight
        goal_change = goal_weight - start_weight

        if goal_change != 0:
            progress = (total_change / goal_change) * 100
        else:
            progress = 100.0 if current_weight == goal_weight else 0.0

        return {
            "current_weight": current_weight,
            "start_weight": start_weight,
            "goal_weight": goal_weight,
            "total_change": total_change,
            "goal_change": goal_change,
            "progress_percent": progress
        }
