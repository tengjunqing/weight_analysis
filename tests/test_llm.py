"""LLM 集成模块测试。"""

import json
import pytest
from unittest.mock import MagicMock, patch

from weight_analysis.llm import LLMClient, LLMConfig, LLMError
from weight_analysis.models import WeightRecord
from datetime import datetime


class TestLLMConfig:
    """LLMConfig 配置测试类。"""

    def test_default_config(self) -> None:
        """测试默认配置值。"""
        config = LLMConfig()
        assert config.api_key == ""
        assert config.base_url == "https://api.openai.com/v1"
        assert config.model == "gpt-3.5-turbo"
        assert config.max_tokens == 1000
        assert config.temperature == 0.7

    def test_custom_config(self) -> None:
        """测试自定义配置。"""
        config = LLMConfig(
            api_key="test-key",
            base_url="https://custom.api.com/v1",
            model="gpt-4",
            max_tokens=500,
            temperature=0.5,
        )
        assert config.api_key == "test-key"
        assert config.base_url == "https://custom.api.com/v1"
        assert config.model == "gpt-4"
        assert config.max_tokens == 500
        assert config.temperature == 0.5


class TestLLMClient:
    """LLMClient 客户端测试类。"""

    def test_init_with_config(self) -> None:
        """测试使用配置初始化客户端。"""
        config = LLMConfig(api_key="test-key")
        client = LLMClient(config=config)
        assert client.config.api_key == "test-key"

    def test_init_without_config_reads_env(self) -> None:
        """测试无配置时从环境变量读取。"""
        with patch.dict("os.environ", {"LLM_API_KEY": "env-key"}):
            client = LLMClient()
            assert client.config.api_key == "env-key"

    def test_is_configured_true(self) -> None:
        """测试已配置状态。"""
        config = LLMConfig(api_key="test-key")
        client = LLMClient(config=config)
        assert client._is_configured() is True

    def test_is_configured_false(self) -> None:
        """测试未配置状态。"""
        config = LLMConfig(api_key="")
        client = LLMClient(config=config)
        assert client._is_configured() is False

    def test_chat_without_api_key(self) -> None:
        """测试未配置 API 密钥时的对话。"""
        config = LLMConfig(api_key="")
        client = LLMClient(config=config)
        messages = [{"role": "user", "content": "你好"}]
        result = client.chat(messages)
        assert "请配置" in result

    def test_analyze_weight_trend_empty_records(self) -> None:
        """测试空记录列表的趋势分析。"""
        client = LLMClient()
        result = client.analyze_weight_trend([])
        assert "没有" in result

    def test_analyze_weight_trend_local_analysis(self) -> None:
        """测试本地趋势分析（无 API 密钥）。"""
        config = LLMConfig(api_key="")
        client = LLMClient(config=config)

        records = [
            WeightRecord(
                date=datetime(2024, 1, 15), weight=75.0
            ),
            WeightRecord(
                date=datetime(2024, 1, 20), weight=74.5
            ),
        ]

        result = client.analyze_weight_trend(records)
        assert "本地分析" in result
        assert "75.0" in result or "74.5" in result

    def test_generate_suggestion_without_api_key(self) -> None:
        """测试未配置 API 密钥时的建议生成。"""
        config = LLMConfig(api_key="")
        client = LLMClient(config=config)
        result = client.generate_suggestion("分析结果")
        assert "请配置" in result

    @patch("weight_analysis.llm.urllib.request.urlopen")
    def test_chat_with_api(self, mock_urlopen: MagicMock) -> None:
        """测试使用 API 进行对话。"""
        # 模拟 API 响应
        response_data = {
            "choices": [{"message": {"content": "你好！有什么可以帮助你的？"}}]
        }
        response_bytes = json.dumps(response_data).encode("utf-8")

        mock_response = MagicMock()
        mock_response.read.return_value = response_bytes
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_urlopen.return_value = mock_response

        config = LLMConfig(api_key="test-key")
        client = LLMClient(config=config)
        messages = [{"role": "user", "content": "你好"}]
        result = client.chat(messages)
        assert "你好" in result

    @patch("weight_analysis.llm.urllib.request.urlopen")
    def test_make_request_http_error(
        self, mock_urlopen: MagicMock
    ) -> None:
        """测试 HTTP 错误处理。"""
        import urllib.error

        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="", code=401, msg="Unauthorized", hdrs=None, fp=None
        )

        config = LLMConfig(api_key="invalid-key")
        client = LLMClient(config=config)
        messages = [{"role": "user", "content": "你好"}]

        with pytest.raises(LLMError) as exc_info:
            client.chat(messages)
        assert "401" in str(exc_info.value)

    @patch("weight_analysis.llm.urllib.request.urlopen")
    def test_make_request_url_error(
        self, mock_urlopen: MagicMock
    ) -> None:
        """测试网络错误处理。"""
        import urllib.error

        mock_urlopen.side_effect = urllib.error.URLError("连接超时")

        config = LLMConfig(api_key="test-key")
        client = LLMClient(config=config)
        messages = [{"role": "user", "content": "你好"}]

        with pytest.raises(LLMError) as exc_info:
            client.chat(messages)
        assert "网络请求失败" in str(exc_info.value)
