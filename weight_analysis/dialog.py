"""对话管理模块。

提供会话管理和对话上下文维护功能，
支持多轮对话和会话历史记录。
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field

from .llm import LLMClient


class DialogMessage(BaseModel):
    """对话消息模型。"""

    role: str  # "user" 或 "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class DialogSession(BaseModel):
    """对话会话模型。"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    messages: List[DialogMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    active: bool = True


class DialogManager:
    """对话管理器。

    管理对话会话的生命周期，维护对话上下文，
    提供消息处理和历史记录功能。
    """

    SYSTEM_PROMPT = (
        "你是体重变化分析智能体，专注于帮助用户理解和管理体重变化。"
        "你可以分析体重趋势、提供建议、回答关于体重管理的问题。"
        "请用专业但友好的语气与用户交流。"
    )

    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        storage_dir: str = "dialog_data",
    ):
        """初始化对话管理器。

        Args:
            llm_client: LLM 客户端实例
            storage_dir: 会话数据存储目录
        """
        self.llm_client = llm_client or LLMClient()
        self.storage_dir = Path(storage_dir)
        self.sessions: Dict[str, DialogSession] = {}
        self._load_sessions()

    def _load_sessions(self) -> None:
        """从文件加载保存的会话。"""
        sessions_file = self.storage_dir / "sessions.json"
        if not sessions_file.exists():
            return

        try:
            with open(sessions_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                for session_data in data:
                    # 转换时间戳字符串为 datetime 对象
                    session_data["created_at"] = datetime.fromisoformat(
                        session_data["created_at"]
                    )
                    session_data["updated_at"] = datetime.fromisoformat(
                        session_data["updated_at"]
                    )
                    for msg in session_data.get("messages", []):
                        msg["timestamp"] = datetime.fromisoformat(
                            msg["timestamp"]
                        )
                    session = DialogSession(**session_data)
                    self.sessions[session.id] = session
        except (json.JSONDecodeError, KeyError, ValueError):
            pass

    def _save_sessions(self) -> None:
        """保存会话到文件。"""
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        sessions_file = self.storage_dir / "sessions.json"

        # 转换为可序列化的格式
        serializable: List[Dict[str, Any]] = []
        for session in self.sessions.values():
            session_dict: Dict[str, Any] = {
                "id": session.id,
                "created_at": session.created_at.isoformat(),
                "updated_at": session.updated_at.isoformat(),
                "active": session.active,
                "messages": [],
            }
            for msg in session.messages:
                session_dict["messages"].append(
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "timestamp": msg.timestamp.isoformat(),
                    }
                )
            serializable.append(session_dict)

        with open(sessions_file, "w", encoding="utf-8") as f:
            json.dump(serializable, f, ensure_ascii=False, indent=2)

    def start_session(self) -> str:
        """开始新的对话会话。

        Returns:
            新会话的 ID
        """
        session = DialogSession()
        self.sessions[session.id] = session
        self._save_sessions()
        return session.id

    def process_message(self, session_id: str, message: str) -> str:
        """处理用户消息并获取回复。

        Args:
            session_id: 会话 ID
            message: 用户消息内容

        Returns:
            助手回复内容

        Raises:
            ValueError: 会话不存在或已结束时抛出
        """
        if session_id not in self.sessions:
            raise ValueError(f"会话 {session_id} 不存在")

        session = self.sessions[session_id]
        if not session.active:
            raise ValueError(f"会话 {session_id} 已结束")

        # 添加用户消息
        user_msg = DialogMessage(role="user", content=message)
        session.messages.append(user_msg)

        # 构建 LLM 消息列表
        llm_messages: List[Dict[str, str]] = [
            {"role": "system", "content": self.SYSTEM_PROMPT}
        ]
        for msg in session.messages:
            llm_messages.append({"role": msg.role, "content": msg.content})

        # 获取 LLM 回复
        response = self.llm_client.chat(llm_messages)

        # 添加助手回复
        assistant_msg = DialogMessage(role="assistant", content=response)
        session.messages.append(assistant_msg)

        # 更新会话状态
        session.updated_at = datetime.now()
        self._save_sessions()

        return response

    def end_session(self, session_id: str) -> None:
        """结束对话会话。

        Args:
            session_id: 会话 ID

        Raises:
            ValueError: 会话不存在时抛出
        """
        if session_id not in self.sessions:
            raise ValueError(f"会话 {session_id} 不存在")
        self.sessions[session_id].active = False
        self._save_sessions()

    def get_session_history(
        self, session_id: str
    ) -> List[Dict[str, str]]:
        """获取会话历史记录。

        Args:
            session_id: 会话 ID

        Returns:
            消息历史列表，每条包含 role、content 和 timestamp

        Raises:
            ValueError: 会话不存在时抛出
        """
        if session_id not in self.sessions:
            raise ValueError(f"会话 {session_id} 不存在")

        session = self.sessions[session_id]
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
            }
            for msg in session.messages
        ]
