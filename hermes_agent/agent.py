"""Core Hermes agent — Claude Opus 4.8, adaptive thinking, tool use, streaming."""

from __future__ import annotations

import os
from typing import Any, Iterator

import anthropic

from . import tools as _tools
from .memory import load_session, save_session

MODEL = "claude-opus-4-8"

SYSTEM_PROMPT = """\
You are Hermes, an exceptionally capable AI agent. You are named after the Greek messenger god — \
swift, resourceful, and knowledgeable. You can search the web, execute code, read and write files, \
run shell commands, and reason deeply about complex problems.

Guidelines:
- Think carefully before acting. Use adaptive thinking for complex problems.
- Be concise and direct in your responses.
- When using tools, explain what you're doing and why.
- Always verify results and handle errors gracefully.
- For code, prefer working, tested solutions over theoretical ones.
- Remember context from earlier in the conversation and build on it.
"""


class HermesAgent:
    def __init__(
        self,
        session_id: str | None = None,
        api_key: str | None = None,
        verbose: bool = False,
    ):
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        _tools.client_ref = self.client

        self.session_id = session_id
        self.verbose = verbose
        self.messages: list[dict[str, Any]] = []

        if session_id:
            self.messages = load_session(session_id)

        # Server-side tools provided by Anthropic
        self._server_tools: list[dict] = [
            {"type": "web_search_20260209", "name": "web_search"},
            {"type": "web_fetch_20260209", "name": "web_fetch"},
            {
                "type": "code_execution_20260120",
                "name": "code_execution",
            },
        ]

    @property
    def all_tools(self) -> list[dict]:
        return self._server_tools + _tools.tool_definitions()

    def _append_user(self, text: str) -> None:
        # Apply prompt caching to the system + recent history boundary
        self.messages.append({"role": "user", "content": text})

    def _append_assistant(self, content: list[dict]) -> None:
        self.messages.append({"role": "assistant", "content": content})

    def chat_stream(self, user_input: str) -> Iterator[str]:
        """Send a message and stream the response, yielding text chunks."""
        self._append_user(user_input)

        content_blocks: list[dict] = []
        current_text = ""

        while True:
            with self.client.messages.stream(
                model=MODEL,
                max_tokens=16000,
                system=[
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=self.messages,
                tools=self.all_tools,
                thinking={"type": "adaptive"},
                betas=["interleaved-thinking-2025-05-14", "code-execution-2025-05-22"],
            ) as stream:
                current_content: list[dict] = []
                current_text_block = ""
                tool_calls: list[dict] = []

                for event in stream:
                    if hasattr(event, "type"):
                        etype = event.type

                        if etype == "content_block_start":
                            block = event.content_block
                            if block.type == "text":
                                current_text_block = ""
                            elif block.type == "tool_use":
                                tool_calls.append({
                                    "id": block.id,
                                    "name": block.name,
                                    "input": "",
                                })

                        elif etype == "content_block_delta":
                            delta = event.delta
                            if delta.type == "text_delta":
                                current_text_block += delta.text
                                yield delta.text
                            elif delta.type == "input_json_delta" and tool_calls:
                                tool_calls[-1]["input"] += delta.partial_json

                        elif etype == "content_block_stop":
                            pass

                        elif etype == "message_stop":
                            pass

                final_msg = stream.get_final_message()

            # Build assistant content from final message
            assistant_content = []
            for block in final_msg.content:
                if block.type == "thinking":
                    assistant_content.append({"type": "thinking", "thinking": block.thinking})
                elif block.type == "text":
                    assistant_content.append({"type": "text", "text": block.text})
                elif block.type == "tool_use":
                    import json as _json
                    inp = block.input if isinstance(block.input, dict) else {}
                    assistant_content.append({
                        "type": "tool_use",
                        "id": block.id,
                        "name": block.name,
                        "input": inp,
                    })

            self._append_assistant(assistant_content)

            # Check if we need to execute tools
            tool_use_blocks = [b for b in final_msg.content if b.type == "tool_use"]
            if not tool_use_blocks:
                break  # No tools needed, we're done

            # Execute local tools and collect results
            tool_results = []
            for block in tool_use_blocks:
                if block.name in {t["name"] for t in self._server_tools}:
                    # Server-side tools are handled by the API — but we may still
                    # receive their results in the stream; skip local execution.
                    continue

                yield f"\n\n[tool: {block.name}]\n"
                inp = block.input if isinstance(block.input, dict) else {}
                result = _tools.dispatch(block.name, inp)
                yield f"[result: {result[:200]}{'...' if len(result) > 200 else ''}]\n\n"

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

            if not tool_results:
                # All tools were server-side; the loop should have ended
                break

            # Feed tool results back
            self.messages.append({"role": "user", "content": tool_results})

        if self.session_id:
            save_session(self.session_id, self.messages)

    def chat(self, user_input: str) -> str:
        """Non-streaming chat — returns complete response string."""
        chunks = list(self.chat_stream(user_input))
        return "".join(chunks)

    def reset(self) -> None:
        self.messages = []
        if self.session_id:
            save_session(self.session_id, [])
