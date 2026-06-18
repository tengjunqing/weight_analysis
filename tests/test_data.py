"""数据存储测试。"""

import pytest
import tempfile
import os
from pathlib import Path
from datetime import datetime

from weight_analysis.data import DataStore
from weight_analysis.models import WeightRecord


class TestDataStore:
    """DataStore 类测试类。"""

    def setup_method(self) -> None:
        """测试前准备。"""
        # 创建临时文件用于测试
        self.temp_dir = tempfile.mkdtemp()
        self.data_file = os.path.join(self.temp_dir, "test_weight_data.json")
        self.store = DataStore(self.data_file)

    def teardown_method(self) -> None:
        """测试后清理。"""
        # 删除临时文件
        if os.path.exists(self.data_file):
            os.remove(self.data_file)
        os.rmdir(self.temp_dir)

    def test_save_record(self) -> None:
        """测试保存记录。"""
        record = WeightRecord(
            date=datetime(2024, 1, 15, 10, 30),
            weight=75.5
        )

        saved_record = self.store.save_record(record)

        assert saved_record.id == record.id
        assert saved_record.weight == 75.5
        assert len(self.store.records) == 1

    def test_get_all_records(self) -> None:
        """测试获取所有记录。"""
        # 添加多条记录
        record1 = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
        record2 = WeightRecord(date=datetime(2024, 1, 16), weight=76.0)

        self.store.save_record(record1)
        self.store.save_record(record2)

        all_records = self.store.get_all_records()

        assert len(all_records) == 2
        assert all_records[0].weight == 75.0
        assert all_records[1].weight == 76.0

    def test_get_records_with_date_range(self) -> None:
        """测试按日期范围获取记录。"""
        # 添加记录
        record1 = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
        record2 = WeightRecord(date=datetime(2024, 1, 16), weight=76.0)
        record3 = WeightRecord(date=datetime(2024, 1, 17), weight=77.0)

        self.store.save_record(record1)
        self.store.save_record(record2)
        self.store.save_record(record3)

        # 获取指定日期范围的记录
        start_date = datetime(2024, 1, 15, 12, 0)
        end_date = datetime(2024, 1, 16, 12, 0)

        filtered_records = self.store.get_records(start_date, end_date)

        assert len(filtered_records) == 1
        assert filtered_records[0].weight == 76.0

    def test_delete_record(self) -> None:
        """测试删除记录。"""
        record = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
        saved_record = self.store.save_record(record)

        # 删除记录
        result = self.store.delete_record(str(saved_record.id))

        assert result is True
        assert len(self.store.records) == 0

    def test_delete_nonexistent_record(self) -> None:
        """测试删除不存在的记录。"""
        result = self.store.delete_record("nonexistent-id")

        assert result is False

    def test_data_persistence(self) -> None:
        """测试数据持久化。"""
        # 保存记录
        record = WeightRecord(date=datetime(2024, 1, 15), weight=75.0)
        self.store.save_record(record)

        # 创建新的 DataStore 实例
        new_store = DataStore(self.data_file)

        # 验证数据已持久化
        assert len(new_store.records) == 1
        assert new_store.records[0].weight == 75.0

    def test_load_invalid_json(self) -> None:
        """测试加载无效的 JSON 文件。"""
        # 创建无效的 JSON 文件
        with open(self.data_file, "w") as f:
            f.write("invalid json content")

        # 应该能够处理无效 JSON
        store = DataStore(self.data_file)
        assert len(store.records) == 0
