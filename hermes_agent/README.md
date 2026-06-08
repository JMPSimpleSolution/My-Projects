# Hermes Agent

A powerful AI agent built on **Claude Opus 4.8** with adaptive thinking, full tool use, and streaming.

## Features

- **Claude Opus 4.8** — the most capable Claude model
- **Adaptive Thinking** — Claude decides how deeply to reason per query
- **Tool Suite**:
  - 🌐 Web Search (server-side, `web_search_20260209`)
  - 🔗 Web Fetch (server-side, `web_fetch_20260209`)
  - ⚡ Code Execution (server-side sandbox, `code_execution_20260120`)
  - 📄 Read/Write Files (local)
  - 🖥️ Shell Commands (local, 30s timeout)
  - 📁 Directory Listing (local)
  - 🔧 Environment Info (local)
- **Streaming output** — responses stream in real time
- **Persistent sessions** — conversations saved to `~/.hermes/sessions/`
- **Prompt caching** — system prompt cached for efficiency
- **Rich CLI** — syntax highlighting, markdown rendering, session management

## Installation

```bash
pip install -e .
```

Set your API key:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

## Usage

### Interactive REPL
```bash
hermes chat
```

### Resume a session
```bash
hermes chat --session 20240101_120000
```

### Single message
```bash
hermes chat "What is the capital of France?"
```

### List sessions
```bash
hermes sessions
```

## In-REPL Commands

| Command | Description |
|---|---|
| `/help` | Show help |
| `/sessions` | List saved sessions |
| `/load <id>` | Load a previous session |
| `/new` | Start fresh session |
| `/reset` | Clear current history |
| `/history` | Show message history |
| `/exit` | Quit |

## Architecture

```
hermes_agent/
├── agent.py     # Core agent: streaming, tool loop, message history
├── tools.py     # Local tool definitions (file, shell, env)
├── memory.py    # Session persistence (~/.hermes/sessions/)
├── cli.py       # Rich CLI with REPL and single-shot mode
└── setup.py     # Package entry point
```

The agent uses a manual tool loop: after each API response, local tool calls are dispatched and results fed back, continuing until Claude stops calling tools. Server-side tools (web search, code execution) are handled automatically by the API.
