# Secrets (passwords, tokens, API keys)

Rule: never ask the user to type or paste a secret into the chat, and never put one in a file, command line, shell history or config. Anything in the chat goes to the model provider and into the session log.

BloodType has a private vault, `bloodtype secret`. Values are stored in `~/.bloodtype/agent/secrets.json` (owner-only), never printed, and not readable by the agent's file tools.

## Getting a secret from the user

Pick one, in this order:

1. The user pastes it straight into the vault, with the input hidden. Tell them to run this in their own terminal, or with `!` in the prompt:
   ```sh
   bloodtype secret set GITHUB_TOKEN
   ```
2. The user copies the value, and you run a command that reads the clipboard. The value goes into the vault and the clipboard is cleared; you only see the length:
   ```sh
   bloodtype secret set GITHUB_TOKEN --clipboard
   ```
3. A script that sends the clipboard directly to where it belongs, with no copy in between. Write the script so it never echoes the value, for example (macOS):
   ```sh
   pbpaste | some-cli login --with-token
   ```
   Use `wl-paste`, `xclip -selection clipboard -o` or `powershell Get-Clipboard` on other systems.

Ask the user to copy the value first, then run the command. Do not read the clipboard before they say it is copied.

## Using a secret

- Run a command with it in the environment, without seeing it:
  ```sh
  bloodtype secret run GITHUB_TOKEN -- gh api user
  bloodtype secret run GH_TOKEN=GITHUB_TOKEN -- gh api user
  ```
- In `mcp.json` and `models.json`, write `${GITHUB_TOKEN}`, with the `$`. The environment is checked first, then the vault.
- `bloodtype secret list` shows names and lengths only. `bloodtype secret rm NAME` deletes one.

Do not run `bloodtype secret get`, print a secret, or write one to a file. If a tool needs a secret in a file, generate the file with `bloodtype secret run` and a script that writes it with owner-only permissions, and tell the user where it is.

Typing `bloodtype secret run NAME -- printenv NAME` does not show the value: any vault value of 8 characters or more that appears in a tool's output, or in the output of a command the user runs with `!`, is replaced by `[secret NAME]` before the model sees it. Direct access to `secrets.json` and `auth.json` (read, write, edit, grep, or a shell command naming them) is refused in every permission mode, `unrestricted` included. That is a guard against accidents and prompt injection, not a sandbox: a shell can do many things, so run untrusted work somewhere that holds no secrets.
