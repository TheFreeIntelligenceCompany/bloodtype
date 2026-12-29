# Get started

BloodType is a coding agent for your terminal.

## Install

**Mac with Apple silicon**, macOS 15 or newer:

```sh
brew install TheFreeIntelligenceCompany/tap/free-bloodtype-code
```

**Linux on x86-64**, with glibc 2.35 or newer (such as Ubuntu 22.04) and a processor with AVX2:

```sh
npm i -g free-bloodtype-code
```

The second line makes `typo` available in this terminal. To keep it, add the line to your shell's startup file with the full folder path in place of `$PWD`.

Typo needs `curl`. JavaScript extensions and Code Mode scripts also need Node.js 24 or newer. `typo update --self` installs newer releases.

Install script for macOS and Linux, which supports `bloodtype update --self`:

```sh
curl -fsSL https://raw.githubusercontent.com/TheFreeIntelligenceCompany/typo/main/install.sh | sh
```

From source with Rust 1.89 or newer, including on Intel Macs:

```sh
cargo install --locked --path .
```
:::

BloodType needs `curl`. JavaScript extensions and MCP tools also need Node.js 24 or newer.

## Run it

Set a key, move into a project and start:

```sh
export OPENROUTER_API_KEY="your-key"
cd your-project
bloodtype
```

The first start asks three things:

{{shot:session|bloodtype}}

> BloodType edits files and runs commands without asking. To approve them first, see [Permissions](using.html#permissions).

```text
The cart ignores quantities. Fix it and run the tests.
```

Press `Esc` to stop, and `Ctrl+C` twice to quit. `typo -c` continues your last session.

## Use your own key

Run `/provider` inside Typo to add a key or your own server. You can also set the key before you start:

| Provider | Variable |
|---|---|
| OpenRouter | `OPENROUTER_API_KEY` |
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google Gemini | `GEMINI_API_KEY` |
| Mistral | `MISTRAL_API_KEY` |

`/model` switches models. `typo --list-models` prints the ones you can use. For a local server such as Ollama or vLLM, see [Models and providers](../../src/guide/models.md).

## Use it without the interface

```sh
bloodtype -p "Summarize this repository"
```

[Scripts and editors](../../src/guide/automation.md) covers JSON output, RPC, and editors such as Zed.

## Build it yourself

You need [Blood](https://blood-lang.org/) 0.0.24, `curl`, and about 34 GB of free memory for the compiler.

```sh
git clone https://github.com/TheFreeIntelligenceCompany/typo-blood.git
cd typo-blood
blood pkg fetch
blood build --release
./typo --version
```

## Next

- [Keys, commands and sessions](../../docs/GETTING_STARTED.md)
- [Permissions](../../src/guide/permissions.md)
- [Subagents](../../src/guide/subagents.md)

`typo guide` prints the same guide pages in your terminal, for the version you have installed.
