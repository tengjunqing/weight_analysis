"""数据模型定义。"""

from datetime import datetime, date
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class WeightRecord(BaseModel):
    """体重记录模型。"""

    id: UUID = Field(default_factory=uuid4)
    date: datetime
    weight: float = Field(gt=30, lt=300)  # 体重范围：30-300kg
    note: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)


class DailySummary(BaseModel):
    """每日体重摘要。"""

    date: date
    avg_weight: float
    min_weight: float
    max_weight: float
    record_count: int


class WeeklyTrend(BaseModel):
    """每周体重趋势。"""

    week_start: date
    avg_weight: float
    weight_change: float  # 相对上周的变化
    trend: str  # 上升/下降/稳定
