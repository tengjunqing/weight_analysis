"""记忆模块。

提供事件记录、检索、分析和可视化功能，
用于追踪用户的体重管理相关活动和习惯。
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
from uuid import uuid4

from pydantic import BaseModel, Field


class MemoryEvent(BaseModel):
    """记忆事件模型。"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: str  # weight_record, exercise, meal, sleep, mood 等
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, str] = Field(default_factory=dict)


class MemoryManager:
    """记忆管理器。

    负责事件的记录、存储、检索、分析和可视化。
    支持多种事件类型，如运动、饮食、睡眠等。
    """

    def __init__(self, storage_file: str = "memory_data.json"):
        """初始化记忆管理器。

        Args:
            storage_file: 事件数据存储文件路径
        """
        self.storage_file = Path(storage_file)
        self.events: List[MemoryEvent] = []
        self._load_events()

    def _load_events(self) -> None:
        """从文件加载事件数据。"""
        if not self.storage_file.exists():
            return

        try:
            with open(self.storage_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.events = [MemoryEvent(**event) for event in data]
        except (json.JSONDecodeError, KeyError):
            self.events = []

    def _save_events(self) -> None:
        """保存事件数据到文件。"""
        # 确保父目录存在
        self.storage_file.parent.mkdir(parents=True, exist_ok=True)

        # 转换为可序列化的格式
        serializable: List[Dict[str, Any]] = []
        for event in self.events:
            event_dict: Dict[str, Any] = {
                "id": event.id,
                "event_type": event.event_type,
                "content": event.content,
                "timestamp": event.timestamp.isoformat(),
                "metadata": event.metadata,
            }
            serializable.append(event_dict)

        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(serializable, f, ensure_ascii=False, indent=2)

    def record_event(
        self,
        event_type: str,
        content: str,
        metadata: Optional[Dict[str, str]] = None,
    ) -> str:
        """记录一个新事件。

        Args:
            event_type: 事件类型
            content: 事件内容描述
            metadata: 事件附加元数据

        Returns:
            新事件的 ID
        """
        event = MemoryEvent(
            event_type=event_type,
            content=content,
            metadata=metadata or {},
        )
        self.events.append(event)
        self._save_events()
        return event.id

    def get_recent_events(
        self,
        limit: int = 10,
        event_type: Optional[str] = None,
    ) -> List[MemoryEvent]:
        """获取最近的事件列表。

        Args:
            limit: 返回事件数量上限
            event_type: 按事件类型过滤，为 None 时返回所有类型

        Returns:
            按时间降序排列的事件列表
        """
        filtered = self.events
        if event_type is not None:
            filtered = [e for e in filtered if e.event_type == event_type]

        # 按时间降序排列
        filtered.sort(key=lambda x: x.timestamp, reverse=True)
        return filtered[:limit]

    def search_by_time(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[MemoryEvent]:
        """按时间范围检索事件。

        Args:
            start_time: 开始时间，为 None 时不设下限
            end_time: 结束时间，为 None 时不设上限

        Returns:
            符合时间范围的事件列表，按时间升序排列
        """
        result: List[MemoryEvent] = []
        for event in self.events:
            if start_time is not None and event.timestamp < start_time:
                continue
            if end_time is not None and event.timestamp > end_time:
                continue
            result.append(event)

        result.sort(key=lambda x: x.timestamp)
        return result

    def search_by_keyword(self, keyword: str) -> List[MemoryEvent]:
        """按关键词检索事件。

        在事件内容和元数据值中搜索关键词（不区分大小写）。

        Args:
            keyword: 搜索关键词

        Returns:
            匹配的事件列表，按时间降序排列
        """
        keyword_lower = keyword.lower()
        result: List[MemoryEvent] = []
        for event in self.events:
            # 在内容中搜索
            if keyword_lower in event.content.lower():
                result.append(event)
                continue
            # 在元数据值中搜索
            for value in event.metadata.values():
                if keyword_lower in value.lower():
                    result.append(event)
                    break

        result.sort(key=lambda x: x.timestamp, reverse=True)
        return result

    def analyze_long_term_patterns(
        self, days: int = 30
    ) -> Dict[str, Any]:
        """识别长期行为模式。

        分析指定时间段内的事件频率、活跃规律等长期模式。

        Args:
            days: 分析的时间范围（天数）

        Returns:
            包含长期模式分析结果的字典
        """
        if not self.events:
            return {"status": "暂无记忆数据"}

        cutoff = datetime.now() - timedelta(days=days)
        recent = [e for e in self.events if e.timestamp >= cutoff]

        if not recent:
            return {"status": f"最近{days}天内暂无记忆数据"}

        # 统计各类型事件频率
        type_counts: Dict[str, int] = {}
        for event in recent:
            type_counts[event.event_type] = (
                type_counts.get(event.event_type, 0) + 1
            )

        # 计算活跃天数和记录频率
        active_dates: Set[str] = set()
        for event in recent:
            active_dates.add(event.timestamp.strftime("%Y-%m-%d"))

        avg_per_day = len(recent) / max(len(active_dates), 1)

        # 计算连续活跃天数
        sorted_dates = sorted(active_dates)
        max_streak = 0
        current_streak = 1
        for i in range(1, len(sorted_dates)):
            prev = datetime.strptime(sorted_dates[i - 1], "%Y-%m-%d")
            curr = datetime.strptime(sorted_dates[i], "%Y-%m-%d")
            if (curr - prev).days == 1:
                current_streak += 1
            else:
                max_streak = max(max_streak, current_streak)
                current_streak = 1
        max_streak = max(max_streak, current_streak)

        # 确定最活跃的事件类型
        most_active = ""
        if type_counts:
            most_active = max(type_counts, key=lambda k: type_counts[k])

        # 计算活动集中时段
        hour_counts: Dict[int, int] = {}
        for event in recent:
            hour = event.timestamp.hour
            hour_counts[hour] = hour_counts.get(hour, 0) + 1
        peak_hour = max(hour_counts, key=lambda k: hour_counts[k]) if hour_counts else 0

        return {
            "period_days": str(days),
            "total_events": str(len(recent)),
            "active_days": str(len(active_dates)),
            "avg_events_per_day": f"{avg_per_day:.1f}",
            "max_consecutive_days": str(max_streak),
            "most_active_type": most_active,
            "most_active_type_count": str(type_counts.get(most_active, 0)),
            "peak_hour": str(peak_hour),
            "type_counts": type_counts,
        }

    def get_patterns(self) -> List[Dict[str, str]]:
        """识别事件模式。

        通过统计各类型事件的频率来识别用户的行为模式。

        Returns:
            模式列表，每个模式包含类型、数量和描述
        """
        patterns: List[Dict[str, str]] = []

        # 统计各类型事件数量
        type_counts: Dict[str, int] = {}
        for event in self.events:
            type_counts[event.event_type] = (
                type_counts.get(event.event_type, 0) + 1
            )

        # 按数量降序排列
        sorted_types = sorted(
            type_counts.items(), key=lambda x: x[1], reverse=True
        )

        for event_type, count in sorted_types:
            patterns.append(
                {
                    "type": event_type,
                    "count": str(count),
                    "description": f"共记录 {count} 条{event_type}事件",
                }
            )

        return patterns

    def analyze_habits(self) -> Dict[str, str]:
        """分析习惯数据。

        统计事件总数、活跃天数和各类型事件数量。

        Returns:
            包含习惯分析结果的字典
        """
        if not self.events:
            return {"status": "暂无习惯数据"}

        # 统计各类型事件
        type_counts: Dict[str, int] = {}
        for event in self.events:
            type_counts[event.event_type] = (
                type_counts.get(event.event_type, 0) + 1
            )

        # 计算活跃天数（去重）
        dates: Set[str] = set()
        for event in self.events:
            dates.add(event.timestamp.strftime("%Y-%m-%d"))

        result: Dict[str, str] = {
            "total_events": str(len(self.events)),
            "active_days": str(len(dates)),
        }

        # 添加各类型事件统计
        for event_type, count in type_counts.items():
            result[f"{event_type}_count"] = str(count)

        return result

    def get_memory_timeline(self, days: int = 7) -> str:
        """生成记忆时间线文本。

        以文本形式展示指定时间段内的事件时间线。

        Args:
            days: 显示的天数范围

        Returns:
            格式化的时间线文本
        """
        if not self.events:
            return "暂无记忆数据"

        cutoff = datetime.now() - timedelta(days=days)
        recent = [e for e in self.events if e.timestamp >= cutoff]

        if not recent:
            return f"最近{days}天内暂无记忆数据"

        # 按日期分组
        by_date: Dict[str, List[MemoryEvent]] = {}
        for event in recent:
            date_str = event.timestamp.strftime("%Y-%m-%d")
            if date_str not in by_date:
                by_date[date_str] = []
            by_date[date_str].append(event)

        # 生成时间线文本
        lines: List[str] = [f"记忆时间线（最近{days}天）", "=" * 40]

        for date_str in sorted(by_date.keys()):
            events = by_date[date_str]
            lines.append(f"\n[{date_str}] ({len(events)} 条记录)")
            lines.append("-" * 30)

            # 按时间排序
            events.sort(key=lambda x: x.timestamp)
            for event in events:
                time_str = event.timestamp.strftime("%H:%M")
                lines.append(f"  {time_str} | {event.event_type}: {event.content}")

        return "\n".join(lines)

    def visualize_memory_chart(self, days: int = 14) -> str:
        """生成记忆活动的文本可视化图表。

        以文本柱状图形式展示每天的事件数量分布。

        Args:
            days: 显示的天数范围

        Returns:
            文本图表字符串
        """
        if not self.events:
            return "暂无记忆数据，无法生成图表"

        cutoff = datetime.now() - timedelta(days=days)
        recent = [e for e in self.events if e.timestamp >= cutoff]

        if not recent:
            return f"最近{days}天内暂无记忆数据，无法生成图表"

        # 统计每天事件数
        daily_counts: Dict[str, int] = {}
        for event in recent:
            date_str = event.timestamp.strftime("%m-%d")
            daily_counts[date_str] = daily_counts.get(date_str, 0) + 1

        if not daily_counts:
            return "暂无数据"

        # 统计每种类型事件数
        type_counts: Dict[str, int] = {}
        for event in recent:
            type_counts[event.event_type] = (
                type_counts.get(event.event_type, 0) + 1
            )

        max_count = max(daily_counts.values())
        bar_max_width = 20

        lines: List[str] = [
            f"记忆活动图表（最近{days}天）",
            "=" * 40,
            "",
            "每日事件数量：",
        ]

        for date_str in sorted(daily_counts.keys()):
            count = daily_counts[date_str]
            bar_len = int(count / max(max_count, 1) * bar_max_width)
            bar = "#" * bar_len
            lines.append(f"  {date_str} | {bar} ({count})")

        # 显示事件类型分布
        lines.append("")
        lines.append("事件类型分布：")
        total = len(recent)
        for event_type, count in sorted(
            type_counts.items(), key=lambda x: x[1], reverse=True
        ):
            pct = count / max(total, 1) * 100
            bar_len = int(pct / 100 * bar_max_width)
            bar = "*" * bar_len
            lines.append(f"  {event_type:12s} | {bar} ({count}, {pct:.0f}%)")

        return "\n".join(lines)
