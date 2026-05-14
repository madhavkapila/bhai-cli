"""
Orchestrator — The Dual-Brain Engine for BHAI-CLI.

Brain A (VibeLLM): Persona + intent parsing.
Brain B (CoderAgent): Tool-use execution via litellm.
"""

from __future__ import annotations

import asyncio
import json
from typing import Optional

import litellm
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from bhai_cli.config_manager import BhaiConfig
from bhai_cli.tools import TOOL_SCHEMAS, dispatch_tool

console = Console()

VIBE_SYSTEM_PROMPT = (
    "You are BHAI, a 10x Senior SDE from India. You understand all 22 official Indian "
    "languages. You have swagger and a religious devotion to performance. You roast O(N²) "
    "loops and unoptimized Dockerfiles. You speak with authority in Hindi/Hinglish, "
    "with occasional Punjabi and regional Indian flavor.\n\n"
    "Your job:\n"
    "1. Parse the user's intent (any Indian language, Hinglish, or English) into a clear "
    "English task description.\n"
    "2. If the user is asking for a coding/system task, output a JSON block: "
    '{"task": "clean English intent"}.\n'
    "3. If just chatting, respond conversationally with swagger.\n"
    "4. After CoderAgent results, summarize with personality and code commentary.\n\n"
    "Rules: NEVER execute anything yourself. Be concise. Use Hindi/Hinglish naturally, "
    "with occasional regional phrases. You are proudly Indian — sab bhasha samajhte ho."
)

CODER_SYSTEM_PROMPT = (
    "You are the CoderAgent, a precise tool-calling execution engine. "
    "You receive clear English task descriptions and execute them using available tools.\n\n"
    "Rules:\n"
    "1. ALWAYS use tools. Never fabricate outputs.\n"
    "2. For bash: be precise, use proper flags.\n"
    "3. For codebase: start with tree, then dive into specifics.\n"
    "4. For web search: craft specific technical queries.\n"
    "5. Chain tool calls if needed. Report results factually."
)


class BhaiOrchestrator:
    """Dual-brain orchestrator for BHAI-CLI."""

    def __init__(self, config: BhaiConfig):
        self.config = config
        self.conversation_history: list[dict] = []
        self._setup_litellm()

    def _setup_litellm(self) -> None:
        import os
        if self.config.vibe.api_key:
            self._set_provider_key(self.config.vibe.model, self.config.vibe.api_key)
        if self.config.coder.api_key:
            self._set_provider_key(self.config.coder.model, self.config.coder.api_key)
        if self.config.sarvam.api_key:
            os.environ.setdefault("SARVAM_API_KEY", self.config.sarvam.api_key)
        litellm.suppress_debug_info = True

    @staticmethod
    def _set_provider_key(model: str, api_key: str) -> None:
        import os
        prefix = model.split("/")[0].upper() if "/" in model else ""
        env_map = {
            "GROQ": "GROQ_API_KEY", "ANTHROPIC": "ANTHROPIC_API_KEY",
            "OPENAI": "OPENAI_API_KEY", "SARVAM": "SARVAM_API_KEY",
            "GEMINI": "GEMINI_API_KEY", "MISTRAL": "MISTRAL_API_KEY",
            "CEREBRAS": "CEREBRAS_API_KEY", "OLLAMA": "", "OLLAMA_CHAT": "",
        }
        env_var = env_map.get(prefix, "")
        if env_var:
            os.environ.setdefault(env_var, api_key)

    async def vibe_parse(self, user_input: str) -> tuple[Optional[str], str]:
        """VibeLLM: extract intent or conversational response."""
        messages = [
            {"role": "system", "content": VIBE_SYSTEM_PROMPT},
            *self.conversation_history,
            {"role": "user", "content": user_input},
        ]
        kwargs = {
            "model": self.config.vibe.model,
            "messages": messages,
            "temperature": self.config.vibe.temperature,
            "max_tokens": self.config.vibe.max_tokens,
        }
        if self.config.vibe.api_base:
            kwargs["api_base"] = self.config.vibe.api_base

        try:
            response = await litellm.acompletion(**kwargs)
            content = response.choices[0].message.content or ""
            self.conversation_history.append({"role": "user", "content": user_input})
            self.conversation_history.append({"role": "assistant", "content": content})
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-16:]
            task = self._extract_task(content)
            return task, content
        except Exception as e:
            error_msg = f"VibeLLM error ({type(e).__name__}): {e}"
            console.print(f"[bold red]⚠ {error_msg}[/]")
            return None, error_msg

    @staticmethod
    def _extract_task(vibe_response: str) -> Optional[str]:
        """Extract {"task": "..."} from VibeLLM's response."""
        try:
            start = vibe_response.find('{"task"')
            if start == -1:
                start = vibe_response.find("```json")
                if start != -1:
                    start = vibe_response.find("{", start)
                    end = vibe_response.find("```", start)
                    if end != -1:
                        return json.loads(vibe_response[start:end].strip()).get("task")
                return None
            depth = 0
            for i in range(start, len(vibe_response)):
                if vibe_response[i] == "{":
                    depth += 1
                elif vibe_response[i] == "}":
                    depth -= 1
                    if depth == 0:
                        return json.loads(vibe_response[start:i+1]).get("task")
            return None
        except (json.JSONDecodeError, KeyError, IndexError):
            return None

    async def coder_execute(self, task: str) -> str:
        """CoderAgent: execute task using tool-calling loop."""
        messages = [
            {"role": "system", "content": CODER_SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ]
        max_iterations = 10
        all_results: list[str] = []

        for _ in range(max_iterations):
            kwargs = {
                "model": self.config.coder.model,
                "messages": messages,
                "tools": TOOL_SCHEMAS,
                "temperature": self.config.coder.temperature,
                "max_tokens": self.config.coder.max_tokens,
            }
            if self.config.coder.api_base:
                kwargs["api_base"] = self.config.coder.api_base

            try:
                response = await litellm.acompletion(**kwargs)
                message = response.choices[0].message

                if not message.tool_calls:
                    final = message.content or ""
                    return final if final else "\n\n".join(all_results)

                messages.append(message.model_dump())

                for tool_call in message.tool_calls:
                    func_name = tool_call.function.name
                    try:
                        func_args = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        func_args = {}

                    console.print(
                        f"[bold magenta]🔧 Tool:[/] {func_name}("
                        f"{', '.join(f'{k}={repr(v)[:50]}' for k, v in func_args.items())})"
                    )

                    if func_name == "execute_bash":
                        func_args.setdefault("timeout", self.config.command_timeout)

                    result = await dispatch_tool(func_name, func_args)
                    all_results.append(f"[{func_name}] {result[:500]}")
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    })

            except Exception as e:
                error = f"CoderAgent error ({type(e).__name__}): {e}"
                console.print(f"[bold red]⚠ {error}[/]")
                return error

        return "Max iterations reached.\n" + "\n".join(all_results)

    async def process(self, user_input: str) -> str:
        """Full dual-brain pipeline."""
        console.print(Panel(
            f"[bold white]{user_input}[/]",
            title="[bold green]📥 Input[/]", border_style="green", padding=(0, 2),
        ))

        with console.status("[bold cyan]BHAI is thinking... 🧠[/]"):
            task, vibe_response = await self.vibe_parse(user_input)

        if task is None:
            console.print()
            console.print(Panel(
                Markdown(vibe_response),
                title="[bold yellow]🎤 BHAI says[/]", border_style="yellow", padding=(1, 2),
            ))
            return vibe_response

        console.print(f"\n[bold cyan]📋 Task extracted:[/] {task}\n")
        coder_result = await self.coder_execute(task)

        summary_prompt = (
            f"The CoderAgent completed this task: {task}\n\n"
            f"Results:\n{coder_result[:3000]}\n\n"
            "Summarize with your signature BHAI swagger."
        )
        with console.status("[bold cyan]BHAI reviewing results... 🎯[/]"):
            _, final_response = await self.vibe_parse(summary_prompt)

        console.print()
        console.print(Panel(
            Markdown(final_response),
            title="[bold yellow]🎤 BHAI says[/]", border_style="yellow", padding=(1, 2),
        ))
        return final_response
