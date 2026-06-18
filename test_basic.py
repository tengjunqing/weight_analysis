"""基本功能测试脚本。"""

from datetime import datetime
from weight_analysis.models import WeightRecord, DailySummary, WeeklyTrend
from weight_analysis.data import DataStore
from weight_analysis.analysis import WeightAnalyzer


def test_models() -> None:
    """测试数据模型。"""
    print("测试数据模型...")

    # 测试 WeightRecord
    record = WeightRecord(
        date=datetime(2024, 1, 15, 10, 30),
        weight=75.5,
        note="测试记录"
    )
    assert record.weight == 75.5
    print("✓ WeightRecord 模型正常")

    # 测试 DailySummary
    summary = DailySummary(
        date=datetime(2024, 1, 15).date(),
        avg_weight=75.5,
        min_weight=75.0,
        max_weight=76.0,
        record_count=1
    )
    assert summary.avg_weight == 75.5
    print("✓ DailySummary 模型正常")

    # 测试 WeeklyTrend
    trend = WeeklyTrend(
        week_start=datetime(2024, 1, 15).date(),
        avg_weight=75.5,
        weight_change=-0.5,
        trend="下降"
    )
    assert trend.trend == "下降"
    print("✓ WeeklyTrend 模型正常")


def test_data_store() -> None:
    """测试数据存储。"""
    print("\n测试数据存储...")

    # 创建临时存储
    store = DataStore("test_data.json")

    # 创建测试记录
    record1 = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
    record2 = WeightRecord(date=datetime(2024, 1, 16), weight=76.0)

    # 保存记录
    store.save_record(record1)
    store.save_record(record2)

    # 获取所有记录
    all_records = store.get_all_records()
    assert len(all_records) == 2
    print("✓ 保存和获取记录正常")

    # 测试删除记录
    deleted = store.delete_record(str(record1.id))
    assert deleted is True
    assert len(store.get_all_records()) == 1
    print("✓ 删除记录正常")

    # 清理测试文件
    import os
    if os.path.exists("test_data.json"):
        os.remove("test_data.json")


def test_analyzer() -> None:
    """测试分析模块。"""
    print("\n测试分析模块...")

    # 创建测试数据
    records = [
        WeightRecord(date=datetime(2024, 1, 15), weight=75.0),
        WeightRecord(date=datetime(2024, 1, 15, 12), weight=75.5),
        WeightRecord(date=datetime(2024, 1, 16), weight=76.0),
        WeightRecord(date=datetime(2024, 1, 17), weight=75.8),
    ]

    # 创建分析器
    analyzer = WeightAnalyzer(records)

    # 测试每日摘要
    daily_summaries = analyzer.calculate_daily_summary()
    assert len(daily_summaries) == 3
    print("✓ 每日摘要计算正常")

    # 测试月度统计
    monthly_stats = analyzer.calculate_monthly_stats()
    assert "2024-01_avg" in monthly_stats
    print("✓ 月度统计计算正常")

    # 测试目标进度
    goal_progress = analyzer.calculate_goal_progress(70.0)
    assert "current_weight" in goal_progress
    print("✓ 目标进度计算正常")


def main() -> None:
    """主函数。"""
    print("=" * 50)
    print("开始基本功能测试")
    print("=" * 50)

    test_models()
    test_data_store()
    test_analyzer()

    print("\n" + "=" * 50)
    print("所有基本功能测试通过！")
    print("=" * 50)


if __name__ == "__main__":
    main()
