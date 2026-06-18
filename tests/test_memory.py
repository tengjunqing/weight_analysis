"""记忆系统测试。"""

import os
import shutil
import tempfile
from datetime import datetime, timedelta


from weight_analysis.memory import MemoryEvent, MemoryManager


class TestMemoryEvent:
    """MemoryEvent 模型测试类。"""

    def test_creation(self) -> None:
        """测试创建记忆事件。"""
        event = MemoryEvent(
            event_type="exercise",
            content="跑步30分钟",
        )
        assert event.event_type == "exercise"
        assert event.content == "跑步30分钟"
        assert event.id is not None
        assert isinstance(event.timestamp, datetime)
        assert event.metadata == {}

    def test_with_metadata(self) -> None:
        """测试带元数据的记忆事件。"""
        event = MemoryEvent(
            event_type="meal",
            content="午餐",
            metadata={"calories": "500", "type": "正常"},
        )
        assert event.metadata["calories"] == "500"
        assert event.metadata["type"] == "正常"


class TestMemoryManager:
    """MemoryManager 管理器测试类。"""

    def setup_method(self) -> None:
        """测试前准备。"""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_file = os.path.join(self.temp_dir, "test_memory.json")
        self.manager = MemoryManager(self.storage_file)

    def teardown_method(self) -> None:
        """测试后清理。"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _add_sample_events(self) -> None:
        """添加测试样本事件。"""
        base_time = datetime(2024, 1, 10, 8, 0, 0)
        events = [
            ("exercise", "跑步30分钟"),
            ("meal", "早餐：全麦面包"),
            ("sleep", "睡眠7.5小时"),
            ("exercise", "力量训练45分钟"),
            ("meal", "午餐：鸡胸肉沙拉"),
            ("mood", "心情不错"),
            ("exercise", "瑜伽60分钟"),
            ("meal", "晚餐：蔬菜汤"),
            ("sleep", "睡眠8小时"),
            ("exercise", "游泳40分钟"),
        ]
        for i, (event_type, content) in enumerate(events):
            event = MemoryEvent(
                event_type=event_type,
                content=content,
                timestamp=base_time + timedelta(days=i),
            )
            self.manager.events.append(event)
        self.manager._save_events()

    def test_record_event(self) -> None:
        """测试记录新事件。"""
        event_id = self.manager.record_event(
            "exercise", "跑步30分钟"
        )
        assert event_id is not None
        assert len(self.manager.events) == 1
        assert self.manager.events[0].event_type == "exercise"

    def test_record_event_with_metadata(self) -> None:
        """测试记录带元数据的事件。"""
        event_id = self.manager.record_event(
            "meal", "午餐", metadata={"calories": "600"}
        )
        assert event_id is not None
        assert self.manager.events[0].metadata["calories"] == "600"

    def test_persistence(self) -> None:
        """测试数据持久化。"""
        self.manager.record_event("exercise", "跑步")
        # 创建新实例加载数据
        new_manager = MemoryManager(self.storage_file)
        assert len(new_manager.events) == 1
        assert new_manager.events[0].content == "跑步"

    def test_load_invalid_json(self) -> None:
        """测试加载无效 JSON 文件。"""
        with open(self.storage_file, "w") as f:
            f.write("invalid json")
        manager = MemoryManager(self.storage_file)
        assert len(manager.events) == 0

    def test_get_recent_events(self) -> None:
        """测试获取最近事件。"""
        self._add_sample_events()
        events = self.manager.get_recent_events(limit=3)
        assert len(events) == 3
        # 验证按时间降序排列
        for i in range(len(events) - 1):
            assert events[i].timestamp >= events[i + 1].timestamp

    def test_get_recent_events_filter_type(self) -> None:
        """测试按类型过滤最近事件。"""
        self._add_sample_events()
        events = self.manager.get_recent_events(
            limit=10, event_type="exercise"
        )
        assert len(events) == 4
        for event in events:
            assert event.event_type == "exercise"

    def test_search_by_time(self) -> None:
        """测试按时间范围检索。"""
        self._add_sample_events()
        start = datetime(2024, 1, 12)
        end = datetime(2024, 1, 15)
        events = self.manager.search_by_time(start, end)
        assert len(events) > 0
        for event in events:
            assert event.timestamp >= start
            assert event.timestamp <= end
        # 验证按时间升序排列
        for i in range(len(events) - 1):
            assert events[i].timestamp <= events[i + 1].timestamp

    def test_search_by_time_open_start(self) -> None:
        """测试无开始时间的时间范围检索。"""
        self._add_sample_events()
        end = datetime(2024, 1, 13)
        events = self.manager.search_by_time(end_time=end)
        assert len(events) > 0
        for event in events:
            assert event.timestamp <= end

    def test_search_by_time_open_end(self) -> None:
        """测试无结束时间的时间范围检索。"""
        self._add_sample_events()
        start = datetime(2024, 1, 16)
        events = self.manager.search_by_time(start_time=start)
        assert len(events) > 0
        for event in events:
            assert event.timestamp >= start

    def test_search_by_keyword(self) -> None:
        """测试按关键词检索。"""
        self._add_sample_events()
        events = self.manager.search_by_keyword("跑步")
        assert len(events) == 1
        assert "跑步" in events[0].content

    def test_search_by_keyword_case_insensitive(self) -> None:
        """测试关键词检索不区分大小写。"""
        self.manager.record_event("exercise", "Running")
        events = self.manager.search_by_keyword("running")
        assert len(events) == 1

    def test_search_by_keyword_in_metadata(self) -> None:
        """测试在元数据中搜索关键词。"""
        self.manager.record_event(
            "meal", "午餐", metadata={"type": "低卡饮食"}
        )
        events = self.manager.search_by_keyword("低卡")
        assert len(events) == 1

    def test_search_by_keyword_no_match(self) -> None:
        """测试关键词无匹配结果。"""
        self._add_sample_events()
        events = self.manager.search_by_keyword("不存在的内容")
        assert len(events) == 0

    def test_analyze_long_term_patterns_empty(self) -> None:
        """测试空数据的长期模式分析。"""
        result = self.manager.analyze_long_term_patterns()
        assert "暂无" in result["status"]

    def test_analyze_long_term_patterns(self) -> None:
        """测试长期模式分析。"""
        # 添加近期事件（使用当前时间附近的时间戳）
        now = datetime.now()
        for i in range(10):
            event = MemoryEvent(
                event_type="exercise" if i % 2 == 0 else "meal",
                content=f"事件{i}",
                timestamp=now - timedelta(days=i),
            )
            self.manager.events.append(event)

        result = self.manager.analyze_long_term_patterns(days=15)
        assert "total_events" in result
        assert "active_days" in result
        assert "avg_events_per_day" in result
        assert "max_consecutive_days" in result
        assert "most_active_type" in result
        assert "peak_hour" in result
        assert result["total_events"] == "10"

    def test_get_patterns(self) -> None:
        """测试模式识别。"""
        self._add_sample_events()
        patterns = self.manager.get_patterns()
        assert len(patterns) > 0
        # 应该有 exercise, meal, sleep, mood 等类型
        type_names = [p["type"] for p in patterns]
        assert "exercise" in type_names
        assert "meal" in type_names

    def test_get_patterns_empty(self) -> None:
        """测试空数据的模式识别。"""
        patterns = self.manager.get_patterns()
        assert len(patterns) == 0

    def test_analyze_habits(self) -> None:
        """测试习惯分析。"""
        self._add_sample_events()
        result = self.manager.analyze_habits()
        assert "total_events" in result
        assert "active_days" in result
        assert result["total_events"] == "10"
        assert "exercise_count" in result

    def test_analyze_habits_empty(self) -> None:
        """测试空数据的习惯分析。"""
        result = self.manager.analyze_habits()
        assert "status" in result
        assert "暂无" in result["status"]

    def test_get_memory_timeline(self) -> None:
        """测试记忆时间线生成。"""
        now = datetime.now()
        for i in range(3):
            event = MemoryEvent(
                event_type="exercise",
                content=f"运动{i}",
                timestamp=now - timedelta(hours=i),
            )
            self.manager.events.append(event)

        timeline = self.manager.get_memory_timeline(days=1)
        assert "记忆时间线" in timeline
        assert "exercise" in timeline
        assert "运动" in timeline

    def test_get_memory_timeline_empty(self) -> None:
        """测试空数据的时间线。"""
        timeline = self.manager.get_memory_timeline()
        assert "暂无" in timeline

    def test_visualize_memory_chart(self) -> None:
        """测试记忆图表生成。"""
        now = datetime.now()
        for i in range(5):
            event = MemoryEvent(
                event_type="exercise" if i % 2 == 0 else "meal",
                content=f"事件{i}",
                timestamp=now - timedelta(days=i),
            )
            self.manager.events.append(event)

        chart = self.manager.visualize_memory_chart(days=7)
        assert "记忆活动图表" in chart
        assert "事件类型分布" in chart
        assert "#" in chart  # 柱状图符号

    def test_visualize_memory_chart_empty(self) -> None:
        """测试空数据的图表。"""
        chart = self.manager.visualize_memory_chart()
        assert "暂无" in chart
