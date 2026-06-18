"""对话管理模块测试。"""

import pytest
import tempfile
import os
from datetime import datetime
from unittest.mock import MagicMock

from weight_analysis.dialog import (
    DialogManager,
    DialogMessage,
    DialogSession,
)
from weight_analysis.llm import LLMClient


class TestDialogMessage:
    """DialogMessage 消息测试类。"""

    def test_creation(self) -> None:
        """测试创建对话消息。"""
        msg = DialogMessage(role="user", content="你好")
        assert msg.role == "user"
        assert msg.content == "你好"
        assert isinstance(msg.timestamp, datetime)

    def test_role_types(self) -> None:
        """测试不同角色类型。"""
        user_msg = DialogMessage(role="user", content="问题")
        assistant_msg = DialogMessage(role="assistant", content="回答")

        assert user_msg.role == "user"
        assert assistant_msg.role == "assistant"


class TestDialogSession:
    """DialogSession 会话测试类。"""

    def test_creation(self) -> None:
        """测试创建对话会话。"""
        session = DialogSession()
        assert session.id is not None
        assert len(session.id) > 0
        assert session.messages == []
        assert session.active is True
        assert isinstance(session.created_at, datetime)
        assert isinstance(session.updated_at, datetime)

    def test_add_message(self) -> None:
        """测试添加消息到会话。"""
        session = DialogSession()
        msg = DialogMessage(role="user", content="你好")
        session.messages.append(msg)

        assert len(session.messages) == 1
        assert session.messages[0].content == "你好"


class TestDialogManager:
    """DialogManager 管理器测试类。"""

    def setup_method(self) -> None:
        """测试前准备。"""
        self.temp_dir = tempfile.mkdtemp()
        self.mock_llm = MagicMock(spec=LLMClient)
        self.mock_llm.chat.return_value = "测试回复"
        self.manager = DialogManager(
            llm_client=self.mock_llm,
            storage_dir=self.temp_dir,
        )

    def teardown_method(self) -> None:
        """测试后清理。"""
        import shutil

        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_start_session(self) -> None:
        """测试开始新会话。"""
        session_id = self.manager.start_session()
        assert session_id is not None
        assert len(session_id) > 0
        assert session_id in self.manager.sessions

    def test_process_message(self) -> None:
        """测试处理消息。"""
        session_id = self.manager.start_session()
        response = self.manager.process_message(session_id, "你好")

        assert response == "测试回复"
        assert self.mock_llm.chat.called

        # 验证消息历史
        history = self.manager.get_session_history(session_id)
        assert len(history) == 2  # 用户消息 + 助手回复
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "你好"
        assert history[1]["role"] == "assistant"
        assert history[1]["content"] == "测试回复"

    def test_process_message_nonexistent_session(self) -> None:
        """测试处理不存在的会话消息。"""
        with pytest.raises(ValueError) as exc_info:
            self.manager.process_message("nonexistent", "你好")
        assert "不存在" in str(exc_info.value)

    def test_end_session(self) -> None:
        """测试结束会话。"""
        session_id = self.manager.start_session()
        self.manager.end_session(session_id)

        session = self.manager.sessions[session_id]
        assert session.active is False

    def test_end_session_nonexistent(self) -> None:
        """测试结束不存在的会话。"""
        with pytest.raises(ValueError) as exc_info:
            self.manager.end_session("nonexistent")
        assert "不存在" in str(exc_info.value)

    def test_process_message_ended_session(self) -> None:
        """测试向已结束的会话发送消息。"""
        session_id = self.manager.start_session()
        self.manager.end_session(session_id)

        with pytest.raises(ValueError) as exc_info:
            self.manager.process_message(session_id, "你好")
        assert "已结束" in str(exc_info.value)

    def test_get_session_history_nonexistent(self) -> None:
        """测试获取不存在会话的历史。"""
        with pytest.raises(ValueError) as exc_info:
            self.manager.get_session_history("nonexistent")
        assert "不存在" in str(exc_info.value)

    def test_session_persistence(self) -> None:
        """测试会话持久化。"""
        session_id = self.manager.start_session()
        self.manager.process_message(session_id, "你好")

        # 创建新的管理器实例加载数据
        new_manager = DialogManager(
            llm_client=self.mock_llm,
            storage_dir=self.temp_dir,
        )

        assert session_id in new_manager.sessions
        history = new_manager.get_session_history(session_id)
        assert len(history) == 2

    def test_multiple_sessions(self) -> None:
        """测试多会话管理。"""
        session1 = self.manager.start_session()
        session2 = self.manager.start_session()

        assert session1 != session2
        assert len(self.manager.sessions) == 2

        self.manager.process_message(session1, "会话1的消息")
        self.manager.process_message(session2, "会话2的消息")

        history1 = self.manager.get_session_history(session1)
        history2 = self.manager.get_session_history(session2)

        assert history1[0]["content"] == "会话1的消息"
        assert history2[0]["content"] == "会话2的消息"

    def test_system_prompt_in_messages(self) -> None:
        """测试系统提示词包含在消息中。"""
        session_id = self.manager.start_session()
        self.manager.process_message(session_id, "你好")

        # 验证 LLM 收到的消息包含系统提示
        call_args = self.mock_llm.chat.call_args[0][0]
        assert call_args[0]["role"] == "system"
        assert "体重" in call_args[0]["content"]
