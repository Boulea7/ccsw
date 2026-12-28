# ccsw

[简体中文](README.md) · 繁體中文 · [English](README_EN.md) · [日本語](README_JA.md) · [Русский](README_RU.md)

[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/) [![GitHub Stars](https://img.shields.io/github/stars/Boulea7/ccsw?style=social)](https://github.com/Boulea7/ccsw/stargazers)

在終端機分別切換 Claude Code、Codex 和 Gemini CLI 的服務供應商。例如透過 SSH 登入伺服器後，執行 `ccsw glm` 只會切換 Claude Code，Codex 會保留原本的設定。

## 先查看可用選項

建議使用 Python 3.8+，只需標準函式庫。若要使用模型，請另行安裝對應的 CLI。

```bash
git clone https://github.com/Boulea7/ccsw.git
cd ccsw
python3 ccsw.py --help
python3 ccsw.py list
```

若要使用下文的快捷指令，請在 Bash 或 Zsh 中執行安裝指令碼。

```bash
./bootstrap.sh
```

指令碼會在 `~/.zshrc` 或 `~/.bashrc` 寫入函式與載入環境變數的指令。依提示用 `source` 重新載入該檔案，再執行 `ccsw list`。若找不到指令，請檢查 `_CCSW_PY` 是否指向目前的專案目錄。

## 選擇供應商

只需為要切換的工具設定對應的變數。可使用程序的環境變數，或在 `ccsw.py` 旁建立 `.env.local`（每行 `名稱=值`），前者優先。88code 的兩個變數彼此獨立。

| 供應商 · 別名 | 工具 | 環境變數 |
| --- | --- | --- |
| zhipu · `glm` | Claude Code | `ZHIPU_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Claude Code | `CODE88_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Codex | `CODE88_OPENAI_API_KEY` |
| rightcode · `rc` | Codex | `RIGHTCODE_API_KEY` |
| `vooqi` | Claude Code | `VOOQI_CLAUDE_API_KEY` |
| `vooqi` | Codex | `VOOQI_CODEX_API_KEY` |

[伍六七API](https://vooqi.xyz) 的 `vooqi` 預設分別使用 Claude 分組金鑰（`VOOQI_CLAUDE_API_KEY`）與 GPT 分組金鑰（`VOOQI_CODEX_API_KEY`），兩組金鑰不可混用。設定對應變數後，用 `ccsw claude vooqi` 或 `ccsw codex vooqi` 切換。Claude Code 的連線位址為 `https://vooqi.xyz`，Codex 為 `https://vooqi.xyz/v1`；此預設不設定 Gemini。

以智譜為例，設定好第一列的變數後執行

```bash
ccsw glm
ccsw show
```

- `ccsw glm` 等同於 `ccsw claude zhipu`。智譜會設定 `API_TIMEOUT_MS=3000000` 和 `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`，切換到 88code 時會移除這兩項。
- `cxsw rc` 等同於 `ccsw codex rightcode`。`ccsw all 88` 會依序嘗試三個工具。88code 沒有 Gemini 設定，因此會略過 Gemini。
- 看到 `Skipped` 時，請確認供應商支援該工具，且變數有值。已成功的切換不會自動復原。`show` 讀取 `~/.ccswitch/providers.json` 中的紀錄。請重新啟動 CLI 並送出測試請求，確認服務可用。

## 自訂供應商

執行 `ccsw add work` 可依提示新增或更新設定。也可以替換下列範例網址並預先設定對應變數。單引號可保留變數參照。內建供應商都未預設 Gemini。

```bash
ccsw add work --claude-url https://example.com/anthropic --claude-token '$WORK_CLAUDE' \
  --codex-url https://example.com/v1 --codex-token '$WORK_CODEX' \
  --gemini-key '$WORK_GEMINI' --gemini-auth-type api-key
ccsw alias wk work
gcsw wk
ccsw show
```

`gcsw wk` 等同於 `ccsw gemini work`。`ccsw remove wk` 會刪除自訂供應商及其別名，並清除相關的啟用紀錄。已寫入的 CLI 檔案與環境變數會保留。內建供應商無法刪除。

## 寫入與還原

| CLI | JSON | ~/.ccswitch/ |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` → `env.ANTHROPIC_AUTH_TOKEN`, `env.ANTHROPIC_BASE_URL` | — |
| Codex | `~/.codex/auth.json` → `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `codex.env` |
| Gemini CLI | `~/.gemini/settings.json` → `security.auth.selectedType` | `active.env` → `GEMINI_API_KEY` |

Codex 和 Gemini 的 shell 函式會在目前的終端機套用環境變數。之後載入啟動檔的終端機也會讀取上表的環境檔。在容器或 CI 中直接執行 Python 時，請明確指定工具，例如 `python3 ccsw.py claude glm`。Python 指令和 `ccswitch` 會將 Codex 和 Gemini 的匯出指令（含金鑰）寫到標準輸出，無法直接修改父 shell。請勿記錄輸出、提交本機設定或將金鑰寫入映像檔。

覆寫既有的 CLI JSON 前會在同一目錄產生 `.bak-YYYYmmdd-HHMMSS` 副本。若 JSON 解析失敗或根節點不是物件，程式會嘗試另存 `.corrupt-*` 並中止。還原前先保留目前的檔案，再將確認有效的備份複製回原路徑。請另行核對供應商紀錄、環境檔和目前的 shell，並妥善保護含金鑰的備份。

[CONTRIBUTING](CONTRIBUTING.md) · [GitHub Issues](https://github.com/Boulea7/ccsw/issues) · [MIT © 2025 Boulea7](LICENSE)
