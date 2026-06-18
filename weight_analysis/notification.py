"""通知模块。

提供提醒、成就和周报汇总的通知功能，
支持控制台、文件等多种通知方式。
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List
from uuid import uuid4

from pydantic import BaseModel, Field


class Notification(BaseModel):
    """通知消息模型。"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    content: str
    notification_type: str  # reminder, achievement, summary
    timestamp: datetime = Field(default_factory=datetime.now)
    read: bool = False


class NotificationManager:
    """通知管理器。

    管理通知的创建、发送和调度，
    支持控制台和文件两种通知渠道。
    """

    SUPPORTED_CHANNELS = ("console", "file")

    def __init__(
        self,
        channel: str = "console",
        log_file: str = "notifications.log",
    ):
        """初始化通知管理器。

        Args:
            channel: 通知渠道，支持 'console' 和 'file'
            log_file: 文件通知的日志文件路径（file 渠道使用）
        """
        if channel not in self.SUPPORTED_CHANNELS:
            raise ValueError(
                f"不支持的通知渠道: {channel}，"
                f"支持的渠道: {', '.join(self.SUPPORTED_CHANNELS)}"
            )
        self.channel = channel
        self.log_file = Path(log_file)
        self.notifications: List[Notification] = []
        self._schedules: List[Dict[str, Any]] = []

    def _dispatch(self, notification: Notification) -> None:
        """分发通知到指定渠道。

        Args:
            notification: 通知对象
        """
        if self.channel == "console":
            self._send_console(notification)
        elif self.channel == "file":
            self._send_file(notification)

    def _send_console(self, notification: Notification) -> None:
        """通过控制台发送通知。

        Args:
            notification: 通知对象
        """
        prefix_map = {
            "reminder": "[提醒]",
            "achievement": "[成就]",
            "summary": "[汇总]",
        }
        prefix = prefix_map.get(notification.notification_type, "[通知]")
        timestamp_str = notification.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        print(f"{prefix} [{timestamp_str}] {notification.title}")
        print(f"  {notification.content}")

    def _send_file(self, notification: Notification) -> None:
        """通过文件发送通知。

        Args:
            notification: 通知对象
        """
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        timestamp_str = notification.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        line = (
            f"[{notification.notification_type}] "
            f"[{timestamp_str}] "
            f"{notification.title}: {notification.content}\n"
        )
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line)

    def send_reminder(self, title: str, content: str) -> Notification:
        """发送提醒通知。

        Args:
            title: 提醒标题
            content: 提醒内容

        Returns:
            创建的通知对象
        """
        notification = Notification(
            title=title,
            content=content,
            notification_type="reminder",
        )
        self.notifications.append(notification)
        self._dispatch(notification)
        return notification

    def send_achievement(self, title: str, content: str) -> Notification:
        """发送成就通知。

        Args:
            title: 成就标题
            content: 成就描述

        Returns:
            创建的通知对象
        """
        notification = Notification(
            title=title,
            content=content,
            notification_type="achievement",
        )
        self.notifications.append(notification)
        self._dispatch(notification)
        return notification

    def send_weekly_summary(
        self,
        weight_change: float,
        habit_score: float,
        event_count: int,
    ) -> Notification:
        """发送每周汇总通知。

        Args:
            weight_change: 本周体重变化（kg）
            habit_score: 习惯评分
            event_count: 本周事件数量

        Returns:
            创建的通知对象
        """
        # 根据体重变化确定状态描述
        if weight_change < -0.5:
            status = "体重下降，继续保持！"
        elif weight_change > 0.5:
            status = "体重上升，注意控制饮食。"
        else:
            status = "体重稳定。"

        content = (
            f"本周体重变化: {weight_change:+.1f} kg ({status})\n"
            f"习惯评分: {habit_score:.1f}\n"
            f"记录事件数: {event_count}"
        )
        notification = Notification(
            title="每周汇总",
            content=content,
            notification_type="summary",
        )
        self.notifications.append(notification)
        self._dispatch(notification)
        return notification

    def get_unread(self) -> List[Notification]:
        """获取未读通知列表。

        Returns:
            未读通知列表
        """
        return [n for n in self.notifications if not n.read]

    def mark_all_read(self) -> None:
        """将所有通知标记为已读。"""
        for notification in self.notifications:
            notification.read = True

    def get_history(
        self, limit: int = 10
    ) -> List[Notification]:
        """获取通知历史记录。

        Args:
            limit: 返回数量上限

        Returns:
            按时间降序排列的通知列表
        """
        sorted_notifications = sorted(
            self.notifications,
            key=lambda x: x.timestamp,
            reverse=True,
        )
        return sorted_notifications[:limit]

    def register_schedule(
        self,
        name: str,
        callback: Callable[..., Any],
        interval_seconds: int,
    ) -> None:
        """注册一个定时任务调度。

        注意：此方法仅记录调度信息，实际调度执行需要外部调度器配合。

        Args:
            name: 调度任务名称
            callback: 回调函数
            interval_seconds: 执行间隔（秒）
        """
        self._schedules.append({
            "name": name,
            "callback": callback,
            "interval_seconds": interval_seconds,
            "registered_at": datetime.now().isoformat(),
        })

    def run_pending_schedules(self) -> None:
        """执行所有待执行的调度任务。

        遍历已注册的调度任务，调用其回调函数。
        实际生产中应由外部调度器控制执行频率。
        """
        for schedule in self._schedules:
            callback = schedule["callback"]
            try:
                callback()
            except Exception as e:
                # 调度任务执行失败时发送错误通知
                self.send_reminder(
                    title=f"调度任务失败: {schedule['name']}",
                    content=f"错误信息: {str(e)}",
                )

    def get_schedules(self) -> List[Dict[str, Any]]:
        """获取所有已注册的调度任务信息。

        Returns:
            调度任务信息列表
        """
        return [
            {
                "name": s["name"],
                "interval_seconds": s["interval_seconds"],
                "registered_at": s["registered_at"],
            }
            for s in self._schedules
        ]
