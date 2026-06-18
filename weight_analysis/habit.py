"""习惯融合模块。

提供习惯追踪、评分、建议和可视化功能，
分析习惯与体重变化的关联并生成个性化建议。
"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Set

from .data import DataStore
from .memory import MemoryManager


class HabitIntegrator:
    """习惯与体重关联分析器。

    通过分析习惯事件和体重数据之间的关系，
    提供个性化的体重管理建议和习惯评分。
    """

    def __init__(
        self,
        memory_manager: MemoryManager,
        data_store: DataStore,
    ):
        """初始化习惯融合器。

        Args:
            memory_manager: 记忆管理器实例
            data_store: 数据存储实例
        """
        self.memory_manager = memory_manager
        self.data_store = data_store

    def analyze_correlation(self) -> Dict[str, str]:
        """分析习惯与体重变化的关联。

        通过对比习惯事件日期和体重记录日期的重叠情况，
        识别可能影响体重变化的习惯因素。

        Returns:
            包含关联分析结果的字典
        """
        records = self.data_store.get_all_records()
        if not records:
            return {"status": "暂无体重数据"}

        events = self.memory_manager.get_recent_events(limit=100)
        if not events:
            return {"status": "暂无习惯数据"}

        # 按日期分组体重记录
        weight_by_date: Dict[str, List[float]] = {}
        for record in records:
            date_str = record.date.strftime("%Y-%m-%d")
            if date_str not in weight_by_date:
                weight_by_date[date_str] = []
            weight_by_date[date_str].append(record.weight)

        # 按日期分组习惯事件
        events_by_date: Dict[str, List[str]] = {}
        for event in events:
            date_str = event.timestamp.strftime("%Y-%m-%d")
            if date_str not in events_by_date:
                events_by_date[date_str] = []
            events_by_date[date_str].append(event.event_type)

        # 找出体重记录和习惯事件的重叠日期
        common_dates = set(weight_by_date.keys()) & set(events_by_date.keys())

        if not common_dates:
            return {"status": "体重记录和习惯事件没有重叠日期"}

        # 统计各习惯类型在重叠日期出现的次数
        habit_types: Dict[str, int] = {}
        for date_str in common_dates:
            for habit in events_by_date[date_str]:
                habit_types[habit] = habit_types.get(habit, 0) + 1

        result: Dict[str, str] = {
            "common_dates": str(len(common_dates)),
            "total_weight_records": str(len(records)),
            "total_events": str(len(events)),
        }
        for habit_type, count in habit_types.items():
            result[f"habit_{habit_type}"] = str(count)

        return result

    def get_recommendations(self) -> List[str]:
        """获取个性化建议。

        基于体重趋势和习惯数据，生成针对性的体重管理建议。

        Returns:
            建议列表
        """
        recommendations: List[str] = []

        # 获取体重数据
        records = self.data_store.get_all_records()
        if not records:
            recommendations.append("请先添加体重记录以获取个性化建议。")
            return recommendations

        # 计算体重趋势
        records_sorted = sorted(records, key=lambda x: x.date)
        if len(records_sorted) >= 2:
            recent_change = (
                records_sorted[-1].weight - records_sorted[-2].weight
            )
            if recent_change > 0.5:
                recommendations.append(
                    "体重有所上升，建议适当控制饮食热量摄入，"
                    "减少高糖高脂食物。"
                )
            elif recent_change < -0.5:
                recommendations.append(
                    "体重有所下降，继续保持当前的饮食和运动习惯。"
                )
            else:
                recommendations.append(
                    "体重保持稳定，可以考虑设定新的减重目标。"
                )

        # 检查是否有运动记录
        events = self.memory_manager.get_recent_events(limit=10)
        exercise_events = [
            e for e in events if e.event_type == "exercise"
        ]

        if not exercise_events:
            recommendations.append(
                "建议增加运动记录，有助于更好地分析体重变化原因。"
            )
            recommendations.append(
                "每周至少进行 150 分钟中等强度有氧运动。"
            )

        # 通用建议
        recommendations.append(
            "建议每天定时记录体重，保持数据的连续性。"
        )

        return recommendations

    def track_habit_impact(
        self,
        habit_type: str,
        days: int = 30,
    ) -> Dict[str, str]:
        """追踪习惯对体重的影响。

        分析指定时间段内某种习惯事件与体重变化的关系。

        Args:
            habit_type: 习惯类型
            days: 分析的时间范围（天数）

        Returns:
            包含影响分析结果的字典
        """
        # 获取体重数据
        records = self.data_store.get_all_records()
        if not records:
            return {"status": "暂无体重数据"}

        # 筛选指定时间段内的记录
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_records = [r for r in records if r.date >= cutoff_date]

        if len(recent_records) < 2:
            return {"status": f"最近{days}天内没有足够的体重数据"}

        # 计算体重变化
        weight_change = (
            recent_records[-1].weight - recent_records[0].weight
        )

        # 获取相关习惯事件
        all_events = self.memory_manager.get_recent_events(
            limit=100, event_type=habit_type
        )
        recent_events = [e for e in all_events if e.timestamp >= cutoff_date]

        result: Dict[str, str] = {
            "habit_type": habit_type,
            "period_days": str(days),
            "weight_change": f"{weight_change:+.1f}",
            "habit_count": str(len(recent_events)),
        }

        # 计算每次事件的平均影响
        if recent_events:
            avg_impact = weight_change / len(recent_events)
            result["avg_impact_per_event"] = f"{avg_impact:+.2f} kg/次"

        return result

    def track_daily_habits(
        self,
        days: int = 7,
    ) -> Dict[str, Dict[str, Any]]:
        """记录并统计每日习惯执行情况。

        统计最近N天内每天各类型习惯的执行次数。

        Args:
            days: 统计的天数范围

        Returns:
            按日期组织的习惯执行统计，格式:
            {日期: {习惯类型: 执行次数, ...}, ...}
        """
        cutoff = datetime.now() - timedelta(days=days)
        events = self.memory_manager.get_recent_events(limit=500)

        daily: Dict[str, Dict[str, Any]] = {}
        for event in events:
            if event.timestamp < cutoff:
                continue
            date_str = event.timestamp.strftime("%Y-%m-%d")
            if date_str not in daily:
                daily[date_str] = {}
            type_key = event.event_type
            daily[date_str][type_key] = daily[date_str].get(type_key, 0) + 1

        return daily

    def score_habits(self, days: int = 7) -> Dict[str, Any]:
        """评估习惯执行质量评分。

        基于习惯的连续性、多样性和频率给出综合评分。

        Args:
            days: 评估的时间范围（天数）

        Returns:
            包含评分详情的字典，包括总分、各项得分和等级
        """
        cutoff = datetime.now() - timedelta(days=days)
        events = self.memory_manager.get_recent_events(limit=500)
        recent = [e for e in events if e.timestamp >= cutoff]

        if not recent:
            return {
                "total_score": 0,
                "continuity_score": 0,
                "diversity_score": 0,
                "frequency_score": 0,
                "grade": "无数据",
                "comment": "暂无习惯数据，无法评分",
            }

        # 计算活跃天数
        active_dates: Set[str] = set()
        for event in recent:
            active_dates.add(event.timestamp.strftime("%Y-%m-%d"))

        # 连续性评分：活跃天数占总天数的比例
        continuity = len(active_dates) / max(days, 1) * 100

        # 多样性评分：事件类型种类数（满分5种）
        event_types: Set[str] = set()
        for event in recent:
            event_types.add(event.event_type)
        diversity = min(len(event_types) / 5, 1.0) * 100

        # 频率评分：每天平均事件数（满分3条/天）
        avg_per_day = len(recent) / max(days, 1)
        frequency = min(avg_per_day / 3, 1.0) * 100

        # 综合评分（加权平均）
        total = continuity * 0.4 + diversity * 0.3 + frequency * 0.3

        # 确定等级
        if total >= 80:
            grade = "优秀"
            comment = "习惯执行非常出色，继续保持！"
        elif total >= 60:
            grade = "良好"
            comment = "习惯执行良好，还有提升空间。"
        elif total >= 40:
            grade = "一般"
            comment = "建议增加习惯执行的频率和多样性。"
        else:
            grade = "需改进"
            comment = "习惯执行不足，建议制定明确的计划。"

        return {
            "total_score": round(total, 1),
            "continuity_score": round(continuity, 1),
            "diversity_score": round(diversity, 1),
            "frequency_score": round(frequency, 1),
            "grade": grade,
            "comment": comment,
            "active_days": len(active_dates),
            "event_types": list(event_types),
        }

    def generate_habit_suggestions(
        self, days: int = 30
    ) -> List[str]:
        """基于历史数据生成习惯建议。

        分析最近的习惯执行情况，给出针对性的改进建议。

        Args:
            days: 分析的时间范围（天数）

        Returns:
            建议列表
        """
        suggestions: List[str] = []

        # 获取评分
        score = self.score_habits(days)

        if score["total_score"] == 0:
            suggestions.append("建议开始记录日常习惯，如运动、饮食、睡眠等。")
            suggestions.append("每天至少记录一条习惯事件，建立追踪习惯。")
            return suggestions

        # 基于连续性给建议
        continuity = score["continuity_score"]
        if continuity < 50:
            suggestions.append(
                f"最近{days}天内仅有{score['active_days']}天有记录，"
                "建议每天坚持记录习惯事件。"
            )
        elif continuity < 80:
            suggestions.append("习惯记录较为连续，尝试做到每天都记录。")

        # 基于多样性给建议
        event_types = score.get("event_types", [])
        if len(event_types) < 3:
            suggestions.append(
                "建议增加更多类型的习惯记录，如运动、饮食、睡眠、心情等。"
            )

        if "exercise" not in event_types:
            suggestions.append("建议增加运动记录，运动是体重管理的关键因素。")
        if "meal" not in event_types:
            suggestions.append("建议记录饮食习惯，有助于分析体重变化原因。")
        if "sleep" not in event_types:
            suggestions.append("建议记录睡眠情况，睡眠质量与体重变化密切相关。")

        # 基于频率给建议
        frequency = score["frequency_score"]
        if frequency < 30:
            suggestions.append(
                "习惯记录频率较低，建议每天至少记录2-3条习惯事件。"
            )

        # 体重关联建议
        records = self.data_store.get_all_records()
        if records:
            records_sorted = sorted(records, key=lambda x: x.date)
            if len(records_sorted) >= 2:
                change = records_sorted[-1].weight - records_sorted[0].weight
                if change > 1:
                    suggestions.append(
                        "体重呈上升趋势，建议重点关注饮食控制和运动习惯。"
                    )
                elif change < -1:
                    suggestions.append(
                        "体重呈下降趋势，当前习惯组合效果良好，请继续保持。"
                    )

        if not suggestions:
            suggestions.append("习惯执行情况良好，请继续保持当前的生活方式。")

        return suggestions

    def visualize_habit_chart(self, days: int = 7) -> str:
        """生成习惯执行的文本可视化图表。

        以文本图表形式展示每日习惯执行情况和类型分布。

        Args:
            days: 显示的天数范围

        Returns:
            文本图表字符串
        """
        daily = self.track_daily_habits(days)

        if not daily:
            return f"最近{days}天内暂无习惯数据，无法生成图表"

        # 收集所有习惯类型
        all_types: Set[str] = set()
        for day_data in daily.values():
            all_types.update(day_data.keys())

        if not all_types:
            return "暂无习惯类型数据"

        sorted_types = sorted(all_types)

        lines: List[str] = [
            f"习惯执行图表（最近{days}天）",
            "=" * 50,
            "",
        ]

        # 表头
        header = f"{'日期':8s} |"
        for h_type in sorted_types:
            header += f" {h_type:8s} |"
        lines.append(header)
        lines.append("-" * len(header))

        # 数据行
        max_per_type: Dict[str, int] = {}
        for day_data in daily.values():
            for t in sorted_types:
                count = day_data.get(t, 0)
                max_per_type[t] = max(max_per_type.get(t, 0), count)

        for date_str in sorted(daily.keys()):
            row = f"{date_str:8s} |"
            for t in sorted_types:
                count = daily[date_str].get(t, 0)
                if count > 0:
                    bar = "#" * min(count, 8)
                    row += f" {bar:8s} |"
                else:
                    row += f" {'-':8s} |"
            lines.append(row)

        # 汇总行
        lines.append("")
        lines.append("每日总计：")
        for date_str in sorted(daily.keys()):
            total = sum(daily[date_str].values())
            bar = "#" * min(total, 20)
            lines.append(f"  {date_str} | {bar} ({total})")

        return "\n".join(lines)
