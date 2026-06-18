"""LLM 集成模块。

提供大语言模型客户端，支持 OpenAI 兼容 API，
用于体重趋势分析和个性化建议生成。
"""

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from .models import WeightRecord


@dataclass
class LLMConfig:
    """LLM 配置参数。"""

    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-3.5-turbo"
    max_tokens: int = 1000
    temperature: float = 0.7


class LLMError(Exception):
    """LLM 相关错误。"""

    pass


class LLMClient:
    """LLM 客户端类，支持 OpenAI 兼容 API。

    当未配置 API 密钥时，将返回本地分析结果。
    """

    def __init__(self, config: Optional[LLMConfig] = None):
        """初始化 LLM 客户端。

        Args:
            config: LLM 配置参数，为 None 时从环境变量读取
        """
        if config is None:
            config = LLMConfig(
                api_key=os.environ.get("LLM_API_KEY", ""),
                base_url=os.environ.get(
                    "LLM_BASE_URL", "https://api.openai.com/v1"
                ),
                model=os.environ.get("LLM_MODEL", "gpt-3.5-turbo"),
            )
        self.config = config

    def _is_configured(self) -> bool:
        """检查 LLM 是否已配置 API 密钥。

        Returns:
            是否已配置
        """
        return bool(self.config.api_key)

    def _make_request(self, messages: List[Dict[str, str]]) -> str:
        """发送请求到 LLM API。

        Args:
            messages: 消息列表

        Returns:
            LLM 回复内容

        Raises:
            LLMError: 请求失败时抛出
        """
        url = f"{self.config.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        data: Dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result_bytes = response.read()
                result = json.loads(result_bytes.decode("utf-8"))
                return str(result["choices"][0]["message"]["content"])
        except urllib.error.HTTPError as e:
            raise LLMError(f"LLM API 返回错误 (HTTP {e.code}): {e.reason}")
        except urllib.error.URLError as e:
            raise LLMError(f"LLM 网络请求失败: {e.reason}")
        except (KeyError, json.JSONDecodeError) as e:
            raise LLMError(f"LLM 响应解析失败: {e}")

    def chat(self, messages: List[Dict[str, str]]) -> str:
        """与 LLM 进行对话。

        Args:
            messages: 消息列表，每条包含 role 和 content

        Returns:
            LLM 回复内容
        """
        if not self._is_configured():
            return "请配置 LLM API 密钥以启用智能对话功能。"
        return self._make_request(messages)

    def analyze_weight_trend(self, records: List[WeightRecord]) -> str:
        """分析体重趋势。

        Args:
            records: 体重记录列表

        Returns:
            分析结果文本
        """
        if not records:
            return "没有体重数据可供分析。"

        # 按日期排序
        sorted_records = sorted(records, key=lambda x: x.date)
        weights = [r.weight for r in sorted_records]

        # 准备数据摘要
        summary_lines = [
            "体重数据摘要:",
            f"- 记录数: {len(records)}",
            f"- 日期范围: {sorted_records[0].date.strftime('%Y-%m-%d')}"
            f" 至 {sorted_records[-1].date.strftime('%Y-%m-%d')}",
            f"- 体重范围: {min(weights):.1f} - {max(weights):.1f} kg",
            f"- 平均体重: {sum(weights) / len(weights):.1f} kg",
            f"- 最新体重: {weights[-1]:.1f} kg",
            f"- 总变化: {weights[-1] - weights[0]:+.1f} kg",
        ]
        summary = "\n".join(summary_lines)

        if not self._is_configured():
            return (
                f"[本地分析]\n{summary}\n\n"
                "提示: 配置 LLM API 密钥可获得更深入的智能分析。"
            )

        messages = [
            {
                "role": "system",
                "content": "你是一个专业的体重管理顾问。"
                "请根据用户的体重数据提供专业的趋势分析。",
            },
            {
                "role": "user",
                "content": f"请分析以下体重数据并给出专业建议:\n{summary}",
            },
        ]
        return self._make_request(messages)

    def generate_suggestion(
        self, analysis: str, context: str = ""
    ) -> str:
        """生成个性化建议。

        Args:
            analysis: 分析结果文本
            context: 额外背景信息

        Returns:
            建议文本
        """
        if not self._is_configured():
            return "请配置 LLM API 密钥以获取个性化建议。"

        user_content = f"分析结果:\n{analysis}"
        if context:
            user_content += f"\n\n额外背景:\n{context}"
        user_content += "\n\n请给出3-5条具体、可执行的建议。"

        messages = [
            {
                "role": "system",
                "content": "你是一个专业的体重管理顾问。"
                "请根据分析结果提供具体、可执行的建议。",
            },
            {"role": "user", "content": user_content},
        ]
        return self._make_request(messages)
