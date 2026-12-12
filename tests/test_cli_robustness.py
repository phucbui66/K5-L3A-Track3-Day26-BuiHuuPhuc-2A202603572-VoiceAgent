"""Hồi quy cho lỗi CLI học viên có thể gặp khi chạy trên Windows hoặc điền tài liệu."""

from __future__ import annotations

import os
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

from voice_agent.cli import count_todos, ping_provider
from voice_agent.config import load_config

from .conftest import ROOT


def test_count_todos_counts_unfilled_cells_only():
    text = "Fail nếu còn chữ `TODO`.\n| STT | TODO | TODO |\nTODO: viết phần này"
    assert count_todos(text) == 3


def test_count_todos_ignores_explanation_in_backticks():
    assert count_todos("`voice-agent submission-check` fail nếu còn chữ `TODO`.") == 0


def test_templates_only_have_unfilled_cells_not_instruction_todo():
    """Sau khi điền hết ô bảng, câu hướng dẫn không được làm submission-check fail."""
    for rel in ("ARCHITECTURE.md", "docs/EVALUATION.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        head = text.split("\n## ", 1)[0]
        assert count_todos(head) == 0, rel


def test_cli_output_survives_non_utf8_console(tmp_path):
    """Redirect/pipe trên Windows (cp1252) không được làm CLI crash vì ký tự ✓ ✗."""
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "OPENAI_API_KEY": "sk-test-not-a-real-key"}
    env.pop("PYTHONUTF8", None)
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "eval"],
        cwd=ROOT,
        env=env,
        capture_output=True,
    )
    assert b"UnicodeEncodeError" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode == 0


def test_openrouter_and_openai_speech_keys_are_checked_separately(base_env):
    cfg = load_config(
        {
            **base_env,
            "OPENAI_API_KEY": "openai-audio-test-key",
            "LLM_API_KEY": "openrouter-test-key",
            "LLM_BASE_URL": "https://openrouter.ai/api/v1",
        }
    )
    response = SimpleNamespace(status_code=200)
    with patch("httpx.get", return_value=response) as get:
        assert ping_provider(cfg, "openai", use_llm_key=True) == (True, "key hợp lệ")
        llm_call = get.call_args
        assert llm_call.args[0] == "https://openrouter.ai/api/v1/models"
        assert llm_call.kwargs["headers"]["Authorization"] == "Bearer openrouter-test-key"

        assert ping_provider(cfg, "openai") == (True, "key hợp lệ")
        speech_call = get.call_args
        assert speech_call.args[0] == "https://api.openai.com/v1/models"
        assert speech_call.kwargs["headers"]["Authorization"] == "Bearer openai-audio-test-key"
