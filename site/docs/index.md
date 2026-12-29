# Get started

BloodType is a coding agent for your terminal.

## Install

On macOS with Apple Silicon, or Linux:

```sh
brew install TheFreeIntelligenceCompany/tap/free-bloodtype-code
```

Or with npm, on macOS, Linux or Windows:

```sh
npm i -g free-bloodtype-code
```

:::more Windows, install script or source
Windows PowerShell:

```powershell
irm https://raw.githubusercontent.com/TheFreeIntelligenceCompany/typo/main/install.ps1 | iex
```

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

Type a request and press `Enter`.

{{shot:session|bloodtype}}

> BloodType edits files and runs commands without asking. To approve them first, see [Permissions](using.html#permissions).

For one answer without the interface:

```sh
bloodtype -p "Summarize this repository"
```
