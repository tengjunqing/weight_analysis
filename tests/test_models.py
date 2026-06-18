"""数据模型测试。"""

import pytest
from datetime import datetime, date
from uuid import UUID

from weight_analysis.models import WeightRecord, DailySummary, WeeklyTrend


class TestWeightRecord:
    """WeightRecord 模型测试类。"""

    def test_weight_record_creation(self) -> None:
        """测试创建体重记录。"""
        record = WeightRecord(
            date=datetime(2024, 1, 15, 10, 30),
            weight=75.5
        )

        assert isinstance(record.id, UUID)
        assert record.date == datetime(2024, 1, 15, 10, 30)
        assert record.weight == 75.5
        assert record.note is None
        assert isinstance(record.created_at, datetime)

    def test_weight_record_with_note(self) -> None:
        """测试带备注的体重记录。"""
        record = WeightRecord(
            date=datetime(2024, 1, 15, 10, 30),
            weight=75.5,
            note="运动后"
        )

        assert record.note == "运动后"

    def test_weight_record_validation(self) -> None:
        """测试体重记录验证。"""
        # 测试体重范围验证
        with pytest.raises(Exception):
            WeightRecord(
                date=datetime(2024, 1, 15),
                weight=25.0  # 小于30kg
            )

        with pytest.raises(Exception):
            WeightRecord(
                date=datetime(2024, 1, 15),
                weight=305.0  # 大于300kg
            )

    def test_weight_record_uuid_unique(self) -> None:
        """测试 UUID 唯一性。"""
        record1 = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
        record2 = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)

        assert record1.id != record2.id


class TestDailySummary:
    """DailySummary 模型测试类。"""

    def test_daily_summary_creation(self) -> None:
        """测试创建每日摘要。"""
        summary = DailySummary(
            date=date(2024, 1, 15),
            avg_weight=75.5,
            min_weight=75.0,
            max_weight=76.0,
            record_count=2
        )

        assert summary.date == date(2024, 1, 15)
        assert summary.avg_weight == 75.5
        assert summary.min_weight == 75.0
        assert summary.max_weight == 76.0
        assert summary.record_count == 2


class TestWeeklyTrend:
    """WeeklyTrend 模型测试类。"""

    def test_weekly_trend_creation(self) -> None:
        """测试创建每周趋势。"""
        trend = WeeklyTrend(
            week_start=date(2024, 1, 15),
            avg_weight=75.5,
            weight_change=-0.5,
            trend="下降"
        )

        assert trend.week_start == date(2024, 1, 15)
        assert trend.avg_weight == 75.5
        assert trend.weight_change == -0.5
        assert trend.trend == "下降"

    def test_weekly_trend_types(self) -> None:
        """测试趋势类型。"""
        # 测试有效趋势类型
        for trend_type in ["上升", "下降", "稳定"]:
            trend = WeeklyTrend(
                week_start=date(2024, 1, 15),
                avg_weight=75.5,
                weight_change=0.0,
                trend=trend_type
            )
            assert trend.trend == trend_type
