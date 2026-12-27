# Themes

Blood is the default: a near-black background, bone-white text and blood-red accents.

Type `/theme` to preview and choose a theme, or name one:

```text
/theme blood
```

To use a theme for one run:

```sh
typo --use-theme blood
```

## Built-in themes

| Theme | Look |
|---|---|
| `blood` | Near-black, bone white, blood red |
| `obsidian` | Black, off-white, cyan accents |
| `ember` | Espresso, cream, amber accents |
| `nord` | Slate, frost, ice-blue accents |
| `paper` | Warm white, charcoal, cobalt |
| `freepi` | Night, blue, a bot per agent |
| `freepi-day` | White, blue, a bot per agent |
| `dark`, `light` | A dark or light palette on your terminal's background |
| `system` | Your terminal's own colors |

## Follow light and dark mode

Give two themes, light first. Typo uses the one that matches your terminal:

```json
{ "theme": "paper/blood" }
```

This goes in `~/.typo/agent/settings.json`. Set `"colorBlindFriendly": true` there to show success in blue instead of green.

## The blood palette

| Color | Hex | Used for |
|---|---|---|
| Night | `#090909` | Background |
| Bone | `#f2f2f2` | Text |
| Blood | `#dc1f3a` | Borders and highlights |
| Bright blood | `#f4475f` | Accents, headings and tool names |
| Dark blood | `#4b1a26` | Quiet lines |
| Clot | `#240a11` | Selected rows |
| Parchment | `#d1bc8c` | Code and warnings |
| Sage | `#a3b88c` | Success and added lines |
| Ash | `#a2a2a2` | Secondary text |

HTML exports use the same colors:

```sh
typo --export session.jsonl --use-theme blood
```

## Your own theme

Put a theme file in `~/.typo/agent/themes/` and choose it by name with `/theme`. The [configuration reference](../../docs/CONFIGURATION.md) lists every folder Typo reads.
