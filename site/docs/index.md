# Get started

Typo is a coding agent for your terminal. It reads your code, edits files, runs commands and tests, and works with the model you choose.

## Install

**Mac with Apple silicon**, macOS 15 or newer:

```sh
curl -fsSL https://github.com/TheFreeIntelligenceCompany/typo-blood/releases/download/v0.1.51/typo-0.1.51-aarch64-apple-darwin.tar.gz | tar xz
export PATH="$PWD/typo-0.1.51-aarch64-apple-darwin/bin:$PATH"
```

**Linux on x86-64**, with glibc 2.35 or newer (such as Ubuntu 22.04) and a processor with AVX2:

```sh
curl -fsSL https://github.com/TheFreeIntelligenceCompany/typo-blood/releases/download/v0.1.51/typo-0.1.51-x86_64-unknown-linux-gnu.tar.gz | tar xz
export PATH="$PWD/typo-0.1.51-x86_64-unknown-linux-gnu/bin:$PATH"
```

The second line makes `typo` available in this terminal. To keep it, add the line to your shell's startup file with the full folder path in place of `$PWD`.

Typo needs `curl`. JavaScript extensions and Code Mode scripts also need Node.js 24 or newer. `typo update --self` installs newer releases.

## Start

Go to a project and run:

```sh
cd your-project
typo
```

The first start asks three things:

1. **How Typo should start.** Free models with FreePi, which may use conversations for training, or your own account or API key.
2. **Which theme you want.** Blood is the first choice.
3. **What Typo may do without asking.** "Ask me first" asks before it edits files or runs commands. "Run freely" does both without asking.

Type a request and press `Enter`:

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
typo -p "Summarize this repository"
git diff | typo -p "Review this diff"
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
