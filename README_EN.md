# ccsw

[简体中文](README.md) · [繁體中文](README_TW.md) · English · [日本語](README_JA.md) · [Русский](README_RU.md)

[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/) [![GitHub Stars](https://img.shields.io/github/stars/Boulea7/ccsw?style=social)](https://github.com/Boulea7/ccsw/stargazers)

Switch providers independently for Claude Code, Codex and Gemini CLI from a terminal. On an SSH host, for example, `ccsw glm` changes Claude Code while leaving Codex alone.

## Inspect the defaults

Use Python 3.8+ with the standard library. Install the client you plan to use separately.

```bash
git clone https://github.com/Boulea7/ccsw.git
cd ccsw
python3 ccsw.py --help
python3 ccsw.py list
```

For the shortcuts below, run the installer in Bash or Zsh.

```bash
./bootstrap.sh
```

It adds functions and environment file loaders to `~/.zshrc` or `~/.bashrc`. Run the printed `source` command, then `ccsw list`. If the command is missing, check that `_CCSW_PY` points to the current checkout.

## Choose a provider

Set just the variable for the client you want to switch. Export it in your shell or put one `NAME=value` per line in `.env.local` beside `ccsw.py`. The process environment takes precedence. The two 88code variables are independent.

| Provider · alias | Client | Environment variable |
| --- | --- | --- |
| zhipu · `glm` | Claude Code | `ZHIPU_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Claude Code | `CODE88_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Codex | `CODE88_OPENAI_API_KEY` |
| rightcode · `rc` | Codex | `RIGHTCODE_API_KEY` |
| `vooqi` | Claude Code | `VOOQI_CLAUDE_API_KEY` |
| `vooqi` | Codex | `VOOQI_CODEX_API_KEY` |

For [Vooqi API (伍六七API)](https://vooqi.xyz), use a Claude-group key in `VOOQI_CLAUDE_API_KEY` and a separate GPT-group key in `VOOQI_CODEX_API_KEY`; the keys are not interchangeable. Set the relevant variable, then run `ccsw claude vooqi` or `ccsw codex vooqi`. The preset uses `https://vooqi.xyz` for Claude Code and `https://vooqi.xyz/v1` for Codex. It does not configure Gemini.

For Zhipu, set the variable in the first row and run

```bash
ccsw glm
ccsw show
```

- `ccsw glm` expands to `ccsw claude zhipu`. Zhipu sets `API_TIMEOUT_MS=3000000` and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`. Switching Claude Code to 88code clears both.
- `cxsw rc` means `ccsw codex rightcode`. Use `ccsw all 88` to try all three clients in order. The 88code preset skips Gemini because it has no Gemini settings.
- If you see `Skipped`, check client support and whether the variable is empty. Earlier changes persist. `show` reads the selection recorded in `~/.ccswitch/providers.json`. Start a fresh client session and send a test request to verify access.

## Add your own provider

Use `ccsw add work` to create or update a provider interactively. For the scripted version, replace the example URLs and set the referenced variables first. Single quotes preserve the references. No preset includes Gemini.

```bash
ccsw add work --claude-url https://example.com/anthropic --claude-token '$WORK_CLAUDE' \
  --codex-url https://example.com/v1 --codex-token '$WORK_CODEX' \
  --gemini-key '$WORK_GEMINI' --gemini-auth-type api-key
ccsw alias wk work
gcsw wk
ccsw show
```

`gcsw wk` means `ccsw gemini work`. Running `ccsw remove wk` removes the custom provider, its aliases and active markers. Client files and environment variables remain in place. Built-ins cannot be removed.

## Files and recovery

| CLI | JSON | ~/.ccswitch/ |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` → `env.ANTHROPIC_AUTH_TOKEN`, `env.ANTHROPIC_BASE_URL` | — |
| Codex | `~/.codex/auth.json` → `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `codex.env` |
| Gemini CLI | `~/.gemini/settings.json` → `security.auth.selectedType` | `active.env` → `GEMINI_API_KEY` |

The Codex and Gemini shell functions apply exports to the current shell. Future shells that read the modified startup file also load the environment files above. In containers or CI, specify the client explicitly when calling Python, e.g. `python3 ccsw.py claude glm`. Both the Python entry point and `ccswitch` print Codex and Gemini exports **including secrets** to stdout. They cannot change the parent shell directly. Keep output out of logs, local settings out of Git and secrets out of image layers.

Before replacing an existing client JSON file, ccsw creates a sibling copy ending in `.bak-YYYYmmdd-HHMMSS`. If parsing fails or the root is not an object, it attempts a `.corrupt-*` copy and stops. To recover, preserve the current file and copy a known good backup to the original path. Check the provider store, environment files and live shell separately. Protect backups like credentials.

[CONTRIBUTING](CONTRIBUTING.md) · [GitHub Issues](https://github.com/Boulea7/ccsw/issues) · [MIT © 2025 Boulea7](LICENSE)
