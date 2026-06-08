"""Hermes CLI — interactive REPL and single-shot commands."""

from __future__ import annotations

import sys

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from .agent import HermesAgent
from .memory import list_sessions, new_session_id

app = typer.Typer(help="Hermes — AI agent powered by Claude Opus 4.8")
console = Console()


BANNER = """[bold cyan]
  ██╗  ██╗███████╗██████╗ ███╗   ███╗███████╗███████╗
  ██║  ██║██╔════╝██╔══██╗████╗ ████║██╔════╝██╔════╝
  ███████║█████╗  ██████╔╝██╔████╔██║█████╗  ███████╗
  ██╔══██║██╔══╝  ██╔══██╗██║╚██╔╝██║██╔══╝  ╚════██║
  ██║  ██║███████╗██║  ██║██║ ╚═╝ ██║███████╗███████║
  ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚══════╝╚══════╝
[/bold cyan]
[dim]Powered by Claude Opus 4.8 · Adaptive Thinking · Full Tool Suite[/dim]
"""

HELP_TEXT = """
[bold]Commands:[/bold]
  [cyan]/help[/cyan]         Show this help
  [cyan]/sessions[/cyan]     List saved sessions
  [cyan]/load <id>[/cyan]    Load a previous session
  [cyan]/new[/cyan]          Start a new session
  [cyan]/reset[/cyan]        Clear current session history
  [cyan]/history[/cyan]      Show conversation history
  [cyan]/exit[/cyan]         Exit Hermes
"""


@app.command()
def chat(
    session: str = typer.Option(None, "--session", "-s", help="Session ID to resume"),
    new: bool = typer.Option(False, "--new", "-n", help="Force a new session"),
    message: str = typer.Argument(None, help="Single message (non-interactive)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show extra debug info"),
):
    """Start an interactive chat session with Hermes."""
    # Resolve session
    if new or session is None:
        session_id = new_session_id()
    else:
        session_id = session

    agent = HermesAgent(session_id=session_id, verbose=verbose)

    # Single-shot mode
    if message:
        for chunk in agent.chat_stream(message):
            console.print(chunk, end="")
        console.print()
        return

    # Interactive REPL
    console.print(BANNER)
    console.print(f"[dim]Session: {session_id}[/dim]\n")

    if agent.messages:
        console.print(f"[dim]Resumed session with {len(agent.messages)} messages.[/dim]\n")

    while True:
        try:
            user_input = Prompt.ask("[bold green]You[/bold green]")
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Goodbye.[/dim]")
            break

        if not user_input.strip():
            continue

        # Built-in commands
        cmd = user_input.strip().lower()

        if cmd in ("/exit", "/quit", "/q"):
            console.print("[dim]Goodbye.[/dim]")
            break

        elif cmd == "/help":
            console.print(HELP_TEXT)
            continue

        elif cmd == "/sessions":
            sessions = list_sessions()
            if sessions:
                console.print("[bold]Saved sessions:[/bold]")
                for s in sessions[:20]:
                    marker = " [cyan]← current[/cyan]" if s == session_id else ""
                    console.print(f"  {s}{marker}")
            else:
                console.print("[dim]No saved sessions.[/dim]")
            continue

        elif cmd.startswith("/load "):
            sid = user_input.strip()[6:].strip()
            agent = HermesAgent(session_id=sid, verbose=verbose)
            session_id = sid
            console.print(f"[dim]Loaded session {sid} ({len(agent.messages)} messages).[/dim]")
            continue

        elif cmd == "/new":
            session_id = new_session_id()
            agent = HermesAgent(session_id=session_id, verbose=verbose)
            console.print(f"[dim]New session: {session_id}[/dim]")
            continue

        elif cmd == "/reset":
            agent.reset()
            console.print("[dim]Session history cleared.[/dim]")
            continue

        elif cmd == "/history":
            if not agent.messages:
                console.print("[dim]No history.[/dim]")
            else:
                for msg in agent.messages:
                    role = msg["role"].upper()
                    content = msg["content"]
                    if isinstance(content, str):
                        console.print(f"[bold]{role}:[/bold] {content[:200]}")
                    elif isinstance(content, list):
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                console.print(f"[bold]{role}:[/bold] {block['text'][:200]}")
            continue

        # Normal message
        console.print()
        console.print("[bold blue]Hermes[/bold blue] ", end="")

        response_parts = []
        try:
            for chunk in agent.chat_stream(user_input):
                console.print(chunk, end="", highlight=False)
                response_parts.append(chunk)
        except anthropic.APIError as e:
            console.print(f"\n[red]API error: {e}[/red]")
        except KeyboardInterrupt:
            console.print("\n[dim](interrupted)[/dim]")

        console.print("\n")


@app.command()
def sessions():
    """List all saved sessions."""
    saved = list_sessions()
    if not saved:
        console.print("[dim]No saved sessions found.[/dim]")
    else:
        console.print("[bold]Saved sessions:[/bold]")
        for s in saved:
            console.print(f"  {s}")


def main():
    app()


if __name__ == "__main__":
    main()
