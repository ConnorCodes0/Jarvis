import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from jarvis.config import deep_merge, load_settings


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Isolate tests from any JARVIS_* variables on your real machine."""
    for key in list(os.environ):
        if key.startswith("JARVIS_"):
            monkeypatch.delenv(key)


def write(directory: Path, name: str, text: str) -> None:
    (directory / name).write_text(text, encoding="utf-8")


# ---------- deep_merge ----------
@pytest.mark.parametrize(
    ("base", "override", "expected"),
    [
        ({"a": 1}, {"a": 2}, {"a": 2}),
        ({"a": {"x": 1, "y": 2}}, {"a": {"y": 3}}, {"a": {"x": 1, "y": 3}}),
        ({"a": {"x": 1}}, {"b": 2}, {"a": {"x": 1}, "b": 2}),
        ({"a": {"x": 1}}, {"a": 5}, {"a": 5}),
        ({"a": [1, 2]}, {"a": [3]}, {"a": [3]}),
    ],
)
def test_deep_merge(base: dict, override: dict, expected: dict) -> None:
    assert deep_merge(base, override) == expected


def test_deep_merge_does_not_mutate_inputs() -> None:
    base = {"a": {"x": 1}}
    deep_merge(base, {"a": {"x": 2}})
    assert base == {"a": {"x": 1}}


# ---------- layering ----------
def test_defaults_when_config_dir_empty(tmp_path: Path) -> None:
    s = load_settings(tmp_path, env_file=None)
    assert s.privacy.mode == "hybrid"
    assert s.llm.provider == "anthropic"


def test_default_yaml_is_loaded(tmp_path: Path) -> None:
    write(tmp_path, "default.yaml", "llm:\n  timeout_s: 5\n")
    assert load_settings(tmp_path, env_file=None).llm.timeout_s == 5


def test_local_yaml_overrides_only_what_it_sets(tmp_path: Path) -> None:
    write(tmp_path, "default.yaml", "llm:\n  provider: anthropic\n  timeout_s: 5\n")
    write(tmp_path, "local.yaml", "llm:\n  timeout_s: 30\n")
    s = load_settings(tmp_path, env_file=None)
    assert s.llm.timeout_s == 30
    assert s.llm.provider == "anthropic"


def test_empty_local_yaml_is_fine(tmp_path: Path) -> None:
    write(tmp_path, "local.yaml", "")
    assert load_settings(tmp_path, env_file=None).llm.provider == "anthropic"


def test_env_var_beats_yaml(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write(tmp_path, "local.yaml", "llm:\n  provider: anthropic\n")
    monkeypatch.setenv("JARVIS_LLM__PROVIDER", "ollama")
    assert load_settings(tmp_path, env_file=None).llm.provider == "ollama"


# ---------- safety ----------
def test_secret_is_masked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JARVIS_CLOUD_LLM_API_KEY", "sk-test-123")
    s = load_settings(tmp_path, env_file=None)
    assert "sk-test-123" not in repr(s)
    assert s.cloud_llm_api_key is not None
    assert s.cloud_llm_api_key.get_secret_value() == "sk-test-123"


def test_typo_in_yaml_is_rejected(tmp_path: Path) -> None:
    write(tmp_path, "default.yaml", "llm:\n  provder: ollama\n")
    with pytest.raises(ValidationError):
        load_settings(tmp_path, env_file=None)


def test_local_only_forbids_cloud_provider(tmp_path: Path) -> None:
    write(tmp_path, "default.yaml", "privacy:\n  mode: local_only\nllm:\n  provider: anthropic\n")
    with pytest.raises(ValidationError, match="local_only"):
        load_settings(tmp_path, env_file=None)
