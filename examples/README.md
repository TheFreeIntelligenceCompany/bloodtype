# Typo Runnable Examples

Self-contained, offline examples demonstrating every major mode of **Typo** (a Blood port of the Rust typo, which started as a port of Pi 1.0.0). Each example in the index below uses a local loopback OpenAI-compatible mock server ([mock_provider.py](mock_provider.py)), so you can run the entire suite in seconds with **zero API keys and zero network access**.

## Run All Examples

Run these from the repository root. First build Typo:

```sh
blood pkg fetch
blood build --release
```

Then run every example in the index:

```sh
python3 examples/run_all.py
# Or point at a specific binary:
python3 examples/run_all.py path/to/typo
```

The examples use `./typo` unless you pass a path or set `TYPO_BIN`. They need Python 3; `06` and `07` also need Node.js (24 or newer for the extension in `06`). If you run a single example with `-p` or `--mode json` from a script, note that Typo reads piped standard input to its end.

## Example Index

| Example | What It Demonstrates |
|---|---|
| [01_print_and_tools.py](01_print_and_tools.py) | Single-shot `-p` print mode with built-in `read` and `write` tool execution |
| [02_json_streaming.py](02_json_streaming.py) | Consuming `--mode json` newline-delimited turn, delta, and tool lifecycle events |
| [03_rpc_client.py](03_rpc_client.py) | Driving `typo --mode rpc` over duplex stdin/stdout JSONL (`get_state`, multi-turn `prompt`, `get_messages`, `compact`) |
| [04_sessions_and_export.py](04_sessions_and_export.py) | Persistent sessions (`--session-id`, `--continue`, `--fork`) and self-contained HTML export (`--export`) |
| [05_custom_provider_and_mcp.py](05_custom_provider_and_mcp.py) | Custom provider configuration (`models.json`), `--append-system-prompt`, and calling a stdio MCP server ([mcp_echo_server.py](mcp_echo_server.py)) |
| [06_js_extension_tool.py](06_js_extension_tool.py) | Loading a JS extension ([extensions/word_count.mjs](extensions/word_count.mjs)) via `-e` with a custom tool and `tool_call` permission guard *(requires Node.js)* |
| [07_subagents_streaming.mjs](07_subagents_streaming.mjs) | A Node.js client of `--mode rpc --subagents` with two parallel subagents and their live updates *(requires Node.js)* |
| [08_same_folder_peers.py](08_same_folder_peers.py) | Two sessions in one folder that find and message each other |

The in-process Blood SDK is described in the [RPC & Embedding Guide](../docs/RPC_AND_EMBEDDING.md#mode-0-in-process-blood-sdk).

## Extension recipes

One idea per file, to copy from. [docs/EXTENSIONS.md](../docs/EXTENSIONS.md) explains them.

| Recipe | What it does |
|---|---|
| [extensions/tool.ts](extensions/tool.ts) | A tool the model can call |
| [extensions/command.ts](extensions/command.ts) | A slash command that asks you through `ctx.ui` |
| [extensions/guard.ts](extensions/guard.ts) | Blocks a force push unless you approve it |
| [extensions/context.ts](extensions/context.ts) | Tells the model the git branch before a turn |
| [extensions/state.ts](extensions/state.ts) | Keeps notes in the session |
| [extensions/widget.ts](extensions/widget.ts) | Draws a panel above the editor |
| [extensions/word_count.mjs](extensions/word_count.mjs) | A tool and a guard in one file |

```sh
typo -e examples/extensions/command.ts
```

## Running Against a Real Provider

Every CLI invocation shown in these examples works identically with a real model—just drop the local `models.json` and pass your provider/model:

```sh
export OPENROUTER_API_KEY="your-key"
./typo -p --provider openrouter --model openai/gpt-4o-mini "Read package.blood and summarize its dependencies"
./typo --mode json --no-session --provider openrouter --model openai/gpt-4o-mini "List files in examples/"
./typo --mode rpc --provider openrouter --model openai/gpt-4o-mini
```
