"""Tests for bhai_cli.config_manager."""

from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

from bhai_cli.config_manager import (
    BhaiConfig,
    VibeConfig,
    CoderConfig,
    SarvamConfig,
    load_config,
    save_config,
)


class TestBhaiConfig:
    """Test Pydantic config models."""

    def test_default_config(self):
        cfg = BhaiConfig()
        assert cfg.vibe.model == "sarvam/sarvam-105b"
        assert cfg.coder.model == "groq/llama-3.3-70b-versatile"
        assert cfg.sarvam.stt_model == "saaras:v3"
        assert cfg.sarvam.tts_model == "bulbul:v3"
        assert cfg.command_timeout == 30

    def test_custom_config(self):
        cfg = BhaiConfig(
            vibe=VibeConfig(model="openai/gpt-4o", api_key="test-key"),
            coder=CoderConfig(model="anthropic/claude-sonnet-4-20250514"),
        )
        assert cfg.vibe.model == "openai/gpt-4o"
        assert cfg.vibe.api_key == "test-key"
        assert cfg.coder.model == "anthropic/claude-sonnet-4-20250514"

    def test_temperature_bounds(self):
        with pytest.raises(Exception):
            VibeConfig(temperature=3.0)  # Out of bounds


class TestConfigPersistence:
    """Test save/load cycle."""

    def test_save_and_load(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        cfg = BhaiConfig(
            vibe=VibeConfig(model="ollama/llama3"),
            coder=CoderConfig(model="groq/mixtral-8x7b-32768"),
        )

        with patch("bhai_cli.config_manager.CONFIG_DIR", tmp_path), \
             patch("bhai_cli.config_manager.CONFIG_FILE", config_file):
            save_config(cfg)
            assert config_file.exists()

            loaded = load_config()
            assert loaded.vibe.model == "ollama/llama3"
            assert loaded.coder.model == "groq/mixtral-8x7b-32768"

    def test_cli_overrides(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        cfg = BhaiConfig()

        with patch("bhai_cli.config_manager.CONFIG_DIR", tmp_path), \
             patch("bhai_cli.config_manager.CONFIG_FILE", config_file):
            save_config(cfg)
            loaded = load_config(
                vibe_model_override="openai/gpt-4o",
                coder_model_override="anthropic/claude-sonnet-4-20250514",
            )
            assert loaded.vibe.model == "openai/gpt-4o"
            assert loaded.coder.model == "anthropic/claude-sonnet-4-20250514"

    def test_env_override(self, tmp_path, monkeypatch):
        config_file = tmp_path / "config.yaml"
        cfg = BhaiConfig()

        monkeypatch.setenv("SARVAM_API_KEY", "env-sarvam-key")

        with patch("bhai_cli.config_manager.CONFIG_DIR", tmp_path), \
             patch("bhai_cli.config_manager.CONFIG_FILE", config_file):
            save_config(cfg)
            loaded = load_config()
            assert loaded.sarvam.api_key == "env-sarvam-key"
