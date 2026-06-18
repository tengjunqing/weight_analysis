"""数据存储模块。"""

import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from .models import WeightRecord


class DataStore:
    """体重数据存储类，使用 JSON 文件存储。"""

    def __init__(self, data_file: str = "weight_data.json"):
        """初始化数据存储。

        Args:
            data_file: 数据文件路径
        """
        self.data_file = Path(data_file)
        self.records: List[WeightRecord] = []
        self._load_data()

    def _load_data(self) -> None:
        """从文件加载数据。"""
        if self.data_file.exists():
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.records = [WeightRecord(**record) for record in data]
            except (json.JSONDecodeError, KeyError):
                self.records = []
        else:
            self.records = []

    def _save_data(self) -> None:
        """保存数据到文件。"""
        data = [record.model_dump() for record in self.records]
        # 转换 UUID 和 datetime 为字符串以便 JSON 序列化
        serializable_data = []
        for record in data:
            serializable_record = record.copy()
            serializable_record["id"] = str(serializable_record["id"])
            serializable_record["date"] = serializable_record["date"].isoformat()
            serializable_record["created_at"] = (
                serializable_record["created_at"].isoformat()
            )
            serializable_data.append(serializable_record)

        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(serializable_data, f, ensure_ascii=False, indent=2)

    def save_record(self, record: WeightRecord) -> WeightRecord:
        """保存体重记录。

        Args:
            record: 体重记录

        Returns:
            保存的记录
        """
        self.records.append(record)
        self._save_data()
        return record

    def get_records(self, start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> List[WeightRecord]:
        """获取指定日期范围内的记录。

        Args:
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            体重记录列表
        """
        if start_date is None and end_date is None:
            return self.records

        filtered_records = []
        for record in self.records:
            if start_date and record.date < start_date:
                continue
            if end_date and record.date > end_date:
                continue
            filtered_records.append(record)

        return filtered_records

    def get_all_records(self) -> List[WeightRecord]:
        """获取所有记录。

        Returns:
            所有体重记录列表
        """
        return self.records

    def delete_record(self, record_id: str) -> bool:
        """删除指定 ID 的记录。

        Args:
            record_id: 记录 ID

        Returns:
            是否删除成功
        """
        for i, record in enumerate(self.records):
            if str(record.id) == record_id:
                del self.records[i]
                self._save_data()
                return True
        return False
