"""
Configuration Manager for BHAI-CLI.

Handles persistent YAML config at ~/.config/bhai/config.yaml,
environment variable overrides, and .env file loading.
Pydantic-validated with hot-swap support via CLI flags.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
CONFIG_DIR = Path.home() / ".config" / "bhai"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
ENV_FILE = Path.cwd() / ".env"

# ---------------------------------------------------------------------------
# Pydantic Models
# ---------------------------------------------------------------------------

class SarvamConfig(BaseModel):
    """Sarvam AI credentials and preferences."""
    api_key: str = Field(default="", description="Sarvam API subscription key")
    stt_model: str = Field(default="saaras:v3", description="STT model identifier")
    stt_mode: str = Field(
        default="translate",
        description="STT mode: transcribe | translate | verbatim | translit | codemix",
    )
    tts_model: str = Field(default="bulbul:v3", description="TTS model identifier")
    tts_speaker: str = Field(default="shubh", description="TTS voice speaker name")
    tts_language: str = Field(default="en-IN", description="TTS target language code")


class VibeConfig(BaseModel):
    """VibeLLM (Brain A) configuration."""
    model: str = Field(
        default="sarvam/sarvam-105b",
        description="litellm model string for the VibeLLM (persona brain)",
    )
    api_key: str = Field(default="", description="API key for the VibeLLM provider")
    api_base: str = Field(default="", description="Custom API base URL (for Ollama, etc.)")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, ge=64)


class CoderConfig(BaseModel):
    """CoderAgent (Brain B) configuration."""
    model: str = Field(
        default="groq/llama-3.3-70b-versatile",
        description="litellm model string for the CoderAgent (tool-calling brain)",
    )
    api_key: str = Field(default="", description="API key for the CoderAgent provider")
    api_base: str = Field(default="", description="Custom API base URL (for Ollama, etc.)")
    temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=64)


class BhaiConfig(BaseModel):
    """Root configuration model."""
    vibe: VibeConfig = Field(default_factory=VibeConfig)
    coder: CoderConfig = Field(default_factory=CoderConfig)
    sarvam: SarvamConfig = Field(default_factory=SarvamConfig)
    command_timeout: int = Field(default=30, description="Bash command timeout in seconds")
    audio_fallback_file: str = Field(
        default="",
        description="Path to a pre-recorded audio file for STT fallback (empty = live mic)",
    )


# ---------------------------------------------------------------------------
# Loader / Saver
# ---------------------------------------------------------------------------

def _inject_env_keys(cfg: BhaiConfig) -> BhaiConfig:
    """Override empty API keys with environment variables if available."""
    env_map = {
        "SARVAM_API_KEY": lambda c: setattr(c.sarvam, "api_key", os.getenv("SARVAM_API_KEY", c.sarvam.api_key)),
        "VIBE_API_KEY": lambda c: setattr(c.vibe, "api_key", os.getenv("VIBE_API_KEY", c.vibe.api_key)),
        "CODER_API_KEY": lambda c: setattr(c.coder, "api_key", os.getenv("CODER_API_KEY", c.coder.api_key)),
        # litellm also respects provider-specific env vars like GROQ_API_KEY,
        # ANTHROPIC_API_KEY, OPENAI_API_KEY, etc. natively.
    }
    for env_var, setter in env_map.items():
        if os.getenv(env_var):
            setter(cfg)
    return cfg


def load_config(
    vibe_model_override: Optional[str] = None,
    coder_model_override: Optional[str] = None,
) -> BhaiConfig:
    """
    Load configuration with priority:
      1. CLI flag overrides (highest)
      2. Environment variables / .env
      3. config.yaml
      4. Pydantic defaults (lowest)
    """
    # Load .env if present
    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)

    # Load YAML
    cfg = BhaiConfig()
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r") as f:
            raw = yaml.safe_load(f) or {}
        cfg = BhaiConfig(**raw)

    # Inject env overrides
    cfg = _inject_env_keys(cfg)

    # CLI flag overrides (highest priority)
    if vibe_model_override:
        cfg.vibe.model = vibe_model_override
    if coder_model_override:
        cfg.coder.model = coder_model_override

    return cfg


def save_config(cfg: BhaiConfig) -> Path:
    """Persist configuration to ~/.config/bhai/config.yaml."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = cfg.model_dump()
    with open(CONFIG_FILE, "w") as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False)
    return CONFIG_FILE
