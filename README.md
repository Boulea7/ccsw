# ccsw

简体中文 · [繁體中文](README_TW.md) · [English](README_EN.md) · [日本語](README_JA.md) · [Русский](README_RU.md)

[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/) [![GitHub Stars](https://img.shields.io/github/stars/Boulea7/ccsw?style=social)](https://github.com/Boulea7/ccsw/stargazers)

在终端分别切换 Claude Code、Codex 和 Gemini CLI 的服务商。比如通过 SSH 登录服务器后，用 `ccsw glm` 只切换 Claude Code，Codex 保留原配置。

## 先查看，再安装

建议使用 Python 3.8+，只需标准库。要实际使用模型，请另行安装相应的 CLI。

```bash
git clone https://github.com/Boulea7/ccsw.git
cd ccsw
python3 ccsw.py --help
python3 ccsw.py list
```

要用下文的快捷命令，请在 Bash 或 Zsh 中运行安装脚本。

```bash
./bootstrap.sh
```

脚本向 `~/.zshrc` 或 `~/.bashrc` 写入函数和加载环境变量的命令。按脚本提示用 `source` 重新加载对应文件，再运行 `ccsw list`。若找不到命令，检查 `_CCSW_PY` 是否指向当前仓库。

## 选择服务商

只需为目标工具提供对应变量。可通过当前进程环境或与 `ccsw.py` 同目录的 `.env.local`（每行 `名称=值`）提供，前者优先。88code 的两个变量互相独立。

| 服务商 · 别名 | 工具 | 环境变量 |
| --- | --- | --- |
| zhipu · `glm` | Claude Code | `ZHIPU_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Claude Code | `CODE88_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Codex | `CODE88_OPENAI_API_KEY` |
| rightcode · `rc` | Codex | `RIGHTCODE_API_KEY` |
| `vooqi` | Claude Code | `VOOQI_CLAUDE_API_KEY` |
| `vooqi` | Codex | `VOOQI_CODEX_API_KEY` |

[伍六七API](https://vooqi.xyz) 的 `vooqi` 预设分别使用 Claude 分组密钥（`VOOQI_CLAUDE_API_KEY`）和 GPT 分组密钥（`VOOQI_CODEX_API_KEY`），两组密钥不能混用。设置对应变量后，用 `ccsw claude vooqi` 或 `ccsw codex vooqi` 切换。Claude Code 的接入地址为 `https://vooqi.xyz`，Codex 为 `https://vooqi.xyz/v1`；此预设不配置 Gemini。

以智谱为例，设置好第一行的变量后运行

```bash
ccsw glm
ccsw show
```

- `ccsw glm` 等同于 `ccsw claude zhipu`。智谱设置 `API_TIMEOUT_MS=3000000` 和 `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`，切到 88code 时清除这两项。
- `cxsw rc` 等同于 `ccsw codex rightcode`。只有 `ccsw all 88` 这样的命令才会依次尝试三个工具。88code 没有 Gemini 配置，因此跳过 Gemini。
- 看到 `Skipped` 时检查工具支持和变量是否为空。已成功的切换不会自动回滚。`show` 读取 `~/.ccswitch/providers.json` 中的记录。请新开 CLI 会话，实际发一条测试请求确认可用。

## 自定义服务商

`ccsw add work` 可交互添加或更新。也可以替换下方示例地址，预先设置对应变量。单引号让配置保存变量引用。所有内置服务商均未预设 Gemini。

```bash
ccsw add work --claude-url https://example.com/anthropic --claude-token '$WORK_CLAUDE' \
  --codex-url https://example.com/v1 --codex-token '$WORK_CODEX' \
  --gemini-key '$WORK_GEMINI' --gemini-auth-type api-key
ccsw alias wk work
gcsw wk
ccsw show
```

`gcsw wk` 等同于 `ccsw gemini work`。`ccsw remove wk` 会删除自定义服务商及其别名并清除相关活动标记，已写入的 CLI 文件和环境变量仍保留。内置服务商不可删除。

## 写入与恢复

| CLI | JSON | ~/.ccswitch/ |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` → `env.ANTHROPIC_AUTH_TOKEN`, `env.ANTHROPIC_BASE_URL` | — |
| Codex | `~/.codex/auth.json` → `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `codex.env` |
| Gemini CLI | `~/.gemini/settings.json` → `security.auth.selectedType` | `active.env` → `GEMINI_API_KEY` |

Codex 和 Gemini 的 shell 函数会在当前终端应用导出值，后续加载启动文件的终端也会读取上表的环境文件。容器和 CI 中直接调用 Python 时要写明工具，如 `python3 ccsw.py claude glm`。Python 入口和 `ccswitch` 会将 Codex 和 Gemini 的导出语句（含密钥）写到标准输出，不能直接修改父 shell。请勿记录输出、提交本地配置或把密钥写进镜像。

覆盖已有的 CLI JSON 前会在同目录生成 `.bak-YYYYmmdd-HHMMSS` 副本。JSON 解析失败或根节点不是对象时，程序尝试另存 `.corrupt-*` 并中止。恢复前保留当前文件，再将确认有效的备份复制回原路径。服务商记录、环境文件和当前 shell 需另外核对，备份也应按密钥保护。

[CONTRIBUTING](CONTRIBUTING.md) · [GitHub Issues](https://github.com/Boulea7/ccsw/issues) · [MIT © 2025 Boulea7](LICENSE)
