"""习惯分析测试。"""

import os
import shutil
import tempfile
from datetime import datetime, timedelta


from weight_analysis.data import DataStore
from weight_analysis.habit import HabitIntegrator
from weight_analysis.memory import MemoryEvent, MemoryManager
from weight_analysis.models import WeightRecord


class TestHabitIntegrator:
    """HabitIntegrator 习惯融合器测试类。"""

    def setup_method(self) -> None:
        """测试前准备。"""
        self.temp_dir = tempfile.mkdtemp()
        self.memory_file = os.path.join(self.temp_dir, "test_memory.json")
        self.data_file = os.path.join(self.temp_dir, "test_weight.json")

        self.memory_manager = MemoryManager(self.memory_file)
        self.data_store = DataStore(self.data_file)
        self.integrator = HabitIntegrator(
            self.memory_manager, self.data_store
        )

    def teardown_method(self) -> None:
        """测试后清理。"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _add_weight_records(self, count: int = 5) -> None:
        """添加测试体重记录。"""
        base_date = datetime(2024, 1, 10)
        for i in range(count):
            record = WeightRecord(
                date=base_date + timedelta(days=i),
                weight=75.0 - i * 0.2,
            )
            self.data_store.save_record(record)

    def _add_habit_events(self, days: int = 7) -> None:
        """添加测试习惯事件。"""
        now = datetime.now()
        event_types = [
            "exercise", "meal", "sleep", "exercise",
            "meal", "mood", "exercise",
        ]
        for i in range(days):
            event = MemoryEvent(
                event_type=event_types[i % len(event_types)],
                content=f"测试事件{i}",
                timestamp=now - timedelta(days=i),
            )
            self.memory_manager.events.append(event)
        self.memory_manager._save_events()

    def test_analyze_correlation_no_data(self) -> None:
        """测试无数据的关联分析。"""
        result = self.integrator.analyze_correlation()
        assert "status" in result
        assert "暂无体重数据" in result["status"]

    def test_analyze_correlation_no_events(self) -> None:
        """测试无事件的关联分析。"""
        self._add_weight_records()
        result = self.integrator.analyze_correlation()
        assert "status" in result
        assert "暂无习惯数据" in result["status"]

    def test_analyze_correlation_with_data(self) -> None:
        """测试有数据的关联分析。"""
        # 添加同日期的体重和事件
        now = datetime.now()
        record = WeightRecord(date=now, weight=75.0)
        self.data_store.save_record(record)

        event = MemoryEvent(
            event_type="exercise",
            content="跑步",
            timestamp=now,
        )
        self.memory_manager.events.append(event)
        self.memory_manager._save_events()

        result = self.integrator.analyze_correlation()
        assert "common_dates" in result
        assert int(result["common_dates"]) >= 1

    def test_get_recommendations_no_data(self) -> None:
        """测试无数据的建议生成。"""
        recs = self.integrator.get_recommendations()
        assert len(recs) == 1
        assert "请先添加" in recs[0]

    def test_get_recommendations_with_data(self) -> None:
        """测试有数据的建议生成。"""
        self._add_weight_records()
        self._add_habit_events()
        recs = self.integrator.get_recommendations()
        assert len(recs) > 0

    def test_get_recommendations_weight_increase(self) -> None:
        """测试体重上升时的建议。"""
        now = datetime.now()
        self.data_store.save_record(
            WeightRecord(date=now - timedelta(days=2), weight=74.0)
        )
        self.data_store.save_record(
            WeightRecord(date=now - timedelta(days=1), weight=75.0)
        )
        recs = self.integrator.get_recommendations()
        assert any("上升" in r for r in recs)

    def test_get_recommendations_weight_decrease(self) -> None:
        """测试体重下降时的建议。"""
        now = datetime.now()
        self.data_store.save_record(
            WeightRecord(date=now - timedelta(days=2), weight=76.0)
        )
        self.data_store.save_record(
            WeightRecord(date=now - timedelta(days=1), weight=75.0)
        )
        recs = self.integrator.get_recommendations()
        assert any("下降" in r for r in recs)

    def test_track_habit_impact_no_data(self) -> None:
        """测试无数据的习惯影响追踪。"""
        result = self.integrator.track_habit_impact("exercise")
        assert "status" in result

    def test_track_habit_impact_with_data(self) -> None:
        """测试有数据的习惯影响追踪。"""
        now = datetime.now()
        for i in range(5):
            self.data_store.save_record(
                WeightRecord(
                    date=now - timedelta(days=4 - i),
                    weight=75.0 - i * 0.2,
                )
            )
            self.memory_manager.record_event("exercise", f"运动{i}")

        result = self.integrator.track_habit_impact("exercise", days=10)
        assert result["habit_type"] == "exercise"
        assert "weight_change" in result

    def test_track_daily_habits(self) -> None:
        """测试每日习惯追踪。"""
        self._add_habit_events(days=5)
        daily = self.integrator.track_daily_habits(days=7)
        assert len(daily) > 0
        # 验证结构
        for date_str, types in daily.items():
            assert isinstance(types, dict)
            for type_name, count in types.items():
                assert isinstance(count, int)
                assert count > 0

    def test_track_daily_habits_empty(self) -> None:
        """测试无数据的每日习惯追踪。"""
        daily = self.integrator.track_daily_habits()
        assert len(daily) == 0

    def test_score_habits_empty(self) -> None:
        """测试无数据的习惯评分。"""
        score = self.integrator.score_habits()
        assert score["total_score"] == 0
        assert score["grade"] == "无数据"

    def test_score_habits_with_data(self) -> None:
        """测试有数据的习惯评分。"""
        self._add_habit_events(days=7)
        score = self.integrator.score_habits(days=7)
        assert score["total_score"] > 0
        assert "continuity_score" in score
        assert "diversity_score" in score
        assert "frequency_score" in score
        assert score["grade"] in ["优秀", "良好", "一般", "需改进"]
        assert "comment" in score

    def test_score_habits_components(self) -> None:
        """测试习惯评分子项。"""
        now = datetime.now()
        # 添加高连续性、多样性、频率的数据
        for i in range(7):
            for event_type in ["exercise", "meal", "sleep"]:
                event = MemoryEvent(
                    event_type=event_type,
                    content=f"事件{i}",
                    timestamp=now - timedelta(days=i),
                )
                self.memory_manager.events.append(event)
        self.memory_manager._save_events()

        score = self.integrator.score_habits(days=7)
        assert score["continuity_score"] == 100.0
        assert score["diversity_score"] == 60.0  # 3/5 * 100
        assert score["frequency_score"] == 100.0  # 3 events/day / 3 * 100

    def test_generate_habit_suggestions_empty(self) -> None:
        """测试无数据的习惯建议。"""
        suggestions = self.integrator.generate_habit_suggestions()
        assert len(suggestions) > 0
        assert any("记录" in s for s in suggestions)

    def test_generate_habit_suggestions_with_data(self) -> None:
        """测试有数据的习惯建议。"""
        self._add_habit_events(days=7)
        self._add_weight_records()
        suggestions = self.integrator.generate_habit_suggestions(days=30)
        assert len(suggestions) > 0

    def test_generate_habit_suggestions_low_diversity(self) -> None:
        """测试多样性低时的建议。"""
        now = datetime.now()
        # 只添加一种类型
        for i in range(10):
            event = MemoryEvent(
                event_type="exercise",
                content=f"运动{i}",
                timestamp=now - timedelta(days=i),
            )
            self.memory_manager.events.append(event)
        self.memory_manager._save_events()

        suggestions = self.integrator.generate_habit_suggestions(days=15)
        assert any("增加" in s for s in suggestions)

    def test_visualize_habit_chart(self) -> None:
        """测试习惯图表生成。"""
        self._add_habit_events(days=5)
        chart = self.integrator.visualize_habit_chart(days=7)
        assert "习惯执行图表" in chart
        assert "|" in chart

    def test_visualize_habit_chart_empty(self) -> None:
        """测试空数据的习惯图表。"""
        chart = self.integrator.visualize_habit_chart()
        assert "暂无" in chart
