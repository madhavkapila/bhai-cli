"""
BHAI-CLI — Typer CLI Application.

Commands:
  bhai-code setup   — Interactive configuration wizard
  bhai-code text    — Send a text prompt to BHAI
  bhai-code listen  — Voice input via Sarvam STT → BHAI pipeline
"""

from __future__ import annotations

import asyncio
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import print as rprint

from bhai_cli import __version__
from bhai_cli.config_manager import (
    BhaiConfig,
    VibeConfig,
    CoderConfig,
    SarvamConfig,
    load_config,
    save_config,
    CONFIG_FILE,
)

console = Console()
app = typer.Typer(
    name="bhai-code",
    help="🎤 BHAI — The Dual-Brain AI Coding Agent with Punjabi Swagger.",
    add_completion=False,
    rich_markup_mode="rich",
    no_args_is_help=True,
)


# ---------------------------------------------------------------------------
# Shared Options
# ---------------------------------------------------------------------------

def _version_callback(value: bool) -> None:
    if value:
        console.print(f"[bold cyan]bhai-cli[/] v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        help="Show version and exit.",
        callback=_version_callback,
        is_eager=True,
    ),
) -> None:
    """🎤 BHAI — Your 10x Senior SDE from Punjab."""
    pass


# ---------------------------------------------------------------------------
# bhai-code setup
# ---------------------------------------------------------------------------

@app.command()
def setup() -> None:
    """⚙️  Interactive setup wizard for VibeLLM, CoderAgent, and Sarvam AI."""

    console.print()
    console.print(
        Panel(
            "[bold white]BHAI Setup Wizard[/]\n"
            "[dim]Configure your dual-brain AI coding agent.[/]",
            title="[bold yellow]⚙️  bhai-code setup[/]",
            border_style="yellow",
            padding=(1, 2),
        )
    )

    # Load existing config or defaults
    cfg = load_config()

    # ── VibeLLM (Brain A) ──
    console.print("\n[bold cyan]━━━ Brain A: VibeLLM (Persona & Intent) ━━━[/]\n")
    console.print(
        "[dim]This brain handles the BHAI persona and parses your intent.\n"
        "Use litellm model format: provider/model-name\n"
        "Examples: sarvam/sarvam-105b, groq/llama-3.3-70b-versatile,\n"
        "  openai/gpt-4o, anthropic/claude-sonnet-4-20250514,\n"
        "  gemini/gemini-2.5-flash, ollama/llama3, cerebras/llama-3.3-70b[/]\n"
    )
    cfg.vibe.model = Prompt.ask(
        "VibeLLM model",
        default=cfg.vibe.model,
    )
    cfg.vibe.api_key = Prompt.ask(
        "VibeLLM API key",
        default=cfg.vibe.api_key or "",
        password=True,
    )
    cfg.vibe.api_base = Prompt.ask(
        "VibeLLM API base URL [dim](leave empty for default)[/]",
        default=cfg.vibe.api_base or "",
    )

    # ── CoderAgent (Brain B) ──
    console.print("\n[bold cyan]━━━ Brain B: CoderAgent (Tool Execution) ━━━[/]\n")
    console.print(
        "[dim]This brain executes coding tasks using MCP-style tools.\n"
        "Must support tool-calling. Recommended: Groq, OpenAI, Anthropic, Gemini.\n"
        "Examples: groq/llama-3.3-70b-versatile, openai/gpt-4o,\n"
        "  anthropic/claude-sonnet-4-20250514, gemini/gemini-2.5-flash,\n"
        "  ollama/qwen2.5:72b, mistral/mistral-large-latest[/]\n"
    )
    cfg.coder.model = Prompt.ask(
        "CoderAgent model",
        default=cfg.coder.model,
    )
    cfg.coder.api_key = Prompt.ask(
        "CoderAgent API key",
        default=cfg.coder.api_key or "",
        password=True,
    )
    cfg.coder.api_base = Prompt.ask(
        "CoderAgent API base URL [dim](leave empty for default)[/]",
        default=cfg.coder.api_base or "",
    )

    # ── Sarvam AI (Audio) ──
    console.print("\n[bold cyan]━━━ Sarvam AI (Voice Interface) ━━━[/]\n")
    console.print(
        "[dim]Optional: Enables voice input (STT) and voice output (TTS).\n"
        "Get your key at: https://console.sarvam.ai[/]\n"
    )
    cfg.sarvam.api_key = Prompt.ask(
        "Sarvam API key [dim](leave empty to skip)[/]",
        default=cfg.sarvam.api_key or "",
        password=True,
    )

    # ── Save ──
    path = save_config(cfg)

    console.print()
    console.print(
        Panel(
            f"[bold green]✅ Configuration saved to:[/] {path}\n\n"
            f"[bold]VibeLLM:[/]     {cfg.vibe.model}\n"
            f"[bold]CoderAgent:[/]  {cfg.coder.model}\n"
            f"[bold]Sarvam:[/]      {'Configured ✓' if cfg.sarvam.api_key else 'Skipped (text-only mode)'}",
            title="[bold green]Setup Complete[/]",
            border_style="green",
            padding=(1, 2),
        )
    )


# ---------------------------------------------------------------------------
# bhai-code text
# ---------------------------------------------------------------------------

@app.command()
def text(
    prompt: str = typer.Argument(..., help="Your message to BHAI."),
    vibe_model: Optional[str] = typer.Option(
        None, "--vibe-model", "-vm",
        help="Override VibeLLM model for this run.",
    ),
    coder_model: Optional[str] = typer.Option(
        None, "--coder-model", "-cm",
        help="Override CoderAgent model for this run.",
    ),
    interactive: bool = typer.Option(
        False, "--interactive", "-i",
        help="Enter interactive chat mode after first response.",
    ),
) -> None:
    """💬 Send a text prompt to BHAI."""
    from bhai_cli.orchestrator import BhaiOrchestrator

    cfg = load_config(
        vibe_model_override=vibe_model,
        coder_model_override=coder_model,
    )

    orchestrator = BhaiOrchestrator(cfg)

    # Process initial prompt
    asyncio.run(orchestrator.process(prompt))

    # Interactive mode
    if interactive:
        console.print("\n[bold cyan]Interactive mode — type 'exit' or 'quit' to leave.[/]\n")
        while True:
            try:
                user_input = Prompt.ask("[bold green]You[/]")
                if user_input.strip().lower() in ("exit", "quit", "bye", "chal hatja"):
                    console.print("[bold yellow]BHAI:[/] Chal veere, baad mein milte hain! 🤙")
                    break
                asyncio.run(orchestrator.process(user_input))
            except (KeyboardInterrupt, EOFError):
                console.print("\n[bold yellow]BHAI:[/] Accha theek hai, chal! 👋")
                break


# ---------------------------------------------------------------------------
# bhai-code listen
# ---------------------------------------------------------------------------

@app.command()
def listen(
    vibe_model: Optional[str] = typer.Option(
        None, "--vibe-model", "-vm",
        help="Override VibeLLM model for this run.",
    ),
    coder_model: Optional[str] = typer.Option(
        None, "--coder-model", "-cm",
        help="Override CoderAgent model for this run.",
    ),
    file: Optional[str] = typer.Option(
        None, "--file", "-f",
        help="Path to an audio file instead of live mic.",
    ),
) -> None:
    """🎙️  Voice input — speak to BHAI in any Indian language."""
    from bhai_cli.orchestrator import BhaiOrchestrator
    from bhai_cli.audio_engine import (
        AudioRecorder,
        load_audio_file,
        speech_to_text,
        text_to_speech,
        play_audio,
    )

    cfg = load_config(
        vibe_model_override=vibe_model,
        coder_model_override=coder_model,
    )

    if not cfg.sarvam.api_key:
        console.print(
            "[bold red]⚠ Sarvam API key not configured.[/]\n"
            "Run [cyan]bhai-code setup[/] to add your Sarvam key,\n"
            "or use [cyan]bhai-code text[/] for text-only mode."
        )
        raise typer.Exit(1)

    orchestrator = BhaiOrchestrator(cfg)

    # Determine audio source
    audio_bytes = None
    audio_file = file or cfg.audio_fallback_file

    if audio_file:
        # File-based fallback
        console.print(f"[dim]Loading audio from: {audio_file}[/]")
        audio_bytes = load_audio_file(audio_file)
        if audio_bytes is None:
            raise typer.Exit(1)
    else:
        # Live microphone recording
        recorder = AudioRecorder()
        console.print(
            Panel(
                "[bold white]Press ENTER to start recording, then ENTER again to stop.[/]",
                title="[bold magenta]🎙️  Live Recording[/]",
                border_style="magenta",
                padding=(1, 2),
            )
        )
        input()  # Wait for user to press Enter

        if not recorder.start():
            console.print("[bold red]Failed to start recording. Falling back to text mode.[/]")
            raise typer.Exit(1)

        console.print("[bold red]🔴 Recording... Press ENTER to stop.[/]")
        input()  # Wait for user to press Enter to stop

        audio_bytes = recorder.stop()
        if audio_bytes is None:
            console.print("[bold red]No audio captured.[/]")
            raise typer.Exit(1)

        console.print("[bold green]✅ Audio captured.[/]")

    # STT
    with console.status("[bold cyan]Transcribing with Sarvam Saaras v3... 🎧[/]"):
        success, transcript = asyncio.run(
            speech_to_text(
                audio_bytes,
                api_key=cfg.sarvam.api_key,
                model=cfg.sarvam.stt_model,
                mode=cfg.sarvam.stt_mode,
            )
        )

    if not success:
        console.print(f"[bold red]STT failed:[/] {transcript}")
        console.print("[dim]Falling back to text mode. Use bhai-code text instead.[/]")
        raise typer.Exit(1)

    console.print(f"[bold green]📝 Transcription:[/] {transcript}\n")

    # Process through dual-brain
    result = asyncio.run(orchestrator.process(transcript))

    # TTS response (non-blocking — if it fails, we still showed text)
    async def _speak(text: str) -> None:
        ok, audio = await text_to_speech(
            text,
            api_key=cfg.sarvam.api_key,
            model=cfg.sarvam.tts_model,
            speaker=cfg.sarvam.tts_speaker,
            language=cfg.sarvam.tts_language,
        )
        if ok and audio:
            await play_audio(audio)

    try:
        asyncio.run(_speak(result[:2500]))
    except Exception:
        pass  # TTS failure is non-fatal


# ---------------------------------------------------------------------------
# bhai-code config (show current config)
# ---------------------------------------------------------------------------

@app.command()
def config() -> None:
    """📋 Show current configuration."""
    cfg = load_config()

    table = Table(
        title="BHAI Configuration",
        show_header=True,
        header_style="bold cyan",
        border_style="dim",
    )
    table.add_column("Setting", style="bold")
    table.add_column("Value")

    table.add_row("Config File", str(CONFIG_FILE))
    table.add_row("", "")
    table.add_row("[yellow]VibeLLM Model[/]", cfg.vibe.model)
    table.add_row("VibeLLM API Key", "••••" + cfg.vibe.api_key[-4:] if len(cfg.vibe.api_key) > 4 else "(not set)")
    table.add_row("VibeLLM API Base", cfg.vibe.api_base or "(default)")
    table.add_row("", "")
    table.add_row("[yellow]CoderAgent Model[/]", cfg.coder.model)
    table.add_row("CoderAgent API Key", "••••" + cfg.coder.api_key[-4:] if len(cfg.coder.api_key) > 4 else "(not set)")
    table.add_row("CoderAgent API Base", cfg.coder.api_base or "(default)")
    table.add_row("", "")
    table.add_row("[yellow]Sarvam API Key[/]", "••••" + cfg.sarvam.api_key[-4:] if len(cfg.sarvam.api_key) > 4 else "(not set)")
    table.add_row("STT Model", cfg.sarvam.stt_model)
    table.add_row("TTS Model", cfg.sarvam.tts_model)
    table.add_row("", "")
    table.add_row("Command Timeout", f"{cfg.command_timeout}s")

    console.print()
    console.print(table)
    console.print()


if __name__ == "__main__":
    app()
