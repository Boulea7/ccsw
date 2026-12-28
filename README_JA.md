# ccsw

[简体中文](README.md) · [繁體中文](README_TW.md) · [English](README_EN.md) · 日本語 · [Русский](README_RU.md)

[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/) [![GitHub Stars](https://img.shields.io/github/stars/Boulea7/ccsw?style=social)](https://github.com/Boulea7/ccsw/stargazers)

ターミナルから Claude Code、Codex、Gemini CLI の接続先を個別に切り替えます。たとえば SSH でサーバーにログインして `ccsw glm` を実行すると、Codex の設定を維持したまま Claude Code だけを切り替えられます。

## 初期設定を確認する

Python 3.8 以上を推奨します。標準ライブラリだけで動作します。利用する CLI は別途インストールしてください。

```bash
git clone https://github.com/Boulea7/ccsw.git
cd ccsw
python3 ccsw.py --help
python3 ccsw.py list
```

以下の短縮コマンドを使うには、Bash または Zsh でインストーラーを実行します。

```bash
./bootstrap.sh
```

`~/.zshrc` または `~/.bashrc` に関数と環境変数ファイルを読み込む処理が追加されます。表示された `source` コマンドを実行してから `ccsw list` を試してください。コマンドが見つからない場合は `_CCSW_PY` が現在のスクリプトを指しているか確認します。

## プロバイダーを選ぶ

対象の CLI に必要な変数だけを設定します。シェルでエクスポートするか、`ccsw.py` と同じディレクトリの `.env.local` に 1 行ずつ `名前=値` の形式で記入します。プロセスの環境変数が優先されます。88code の 2 つの変数はそれぞれ設定が必要です。

| プロバイダー · 別名 | ツール | 環境変数 |
| --- | --- | --- |
| zhipu · `glm` | Claude Code | `ZHIPU_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Claude Code | `CODE88_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Codex | `CODE88_OPENAI_API_KEY` |
| rightcode · `rc` | Codex | `RIGHTCODE_API_KEY` |
| `vooqi` | Claude Code | `VOOQI_CLAUDE_API_KEY` |
| `vooqi` | Codex | `VOOQI_CODEX_API_KEY` |

[Vooqi API（伍六七API）](https://vooqi.xyz) の `vooqi` プリセットでは、Claude グループのキーを `VOOQI_CLAUDE_API_KEY`、GPT グループの別のキーを `VOOQI_CODEX_API_KEY` に設定します。キーを使い回すことはできません。対象の変数を設定してから `ccsw claude vooqi` または `ccsw codex vooqi` を実行します。接続先は Claude Code が `https://vooqi.xyz`、Codex が `https://vooqi.xyz/v1` です。このプリセットには Gemini の設定はありません。

智譜を使う場合は、表の先頭の変数を設定してから次のコマンドを実行します。

```bash
ccsw glm
ccsw show
```

- `ccsw glm` は `ccsw claude zhipu` の短縮形です。智譜では `API_TIMEOUT_MS=3000000` と `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` が設定され、Claude Code を 88code に切り替えると両方とも削除されます。
- `cxsw rc` は `ccsw codex rightcode` と同じです。`ccsw all 88` は 3 つのツールを順に処理します。88code には Gemini の設定がないため、Gemini はスキップされます。
- `Skipped` と表示されたら、対象ツールの設定があり、変数が空でないことを確認します。先に成功した変更は残ります。`show` は `~/.ccswitch/providers.json` の記録を表示します。CLI を開き直し、テストリクエストを送って接続を確認してください。

## プロバイダーを追加する

`ccsw add work` で対話形式で追加・更新できます。次の例を使う場合は URL を置き換え、参照先の変数を先に設定してください。シングルクォートで囲むと変数名のまま保存されます。組み込みの設定に Gemini は含まれていません。

```bash
ccsw add work --claude-url https://example.com/anthropic --claude-token '$WORK_CLAUDE' \
  --codex-url https://example.com/v1 --codex-token '$WORK_CODEX' \
  --gemini-key '$WORK_GEMINI' --gemini-auth-type api-key
ccsw alias wk work
gcsw wk
ccsw show
```

`gcsw wk` は `ccsw gemini work` と同じです。`ccsw remove wk` は追加したプロバイダーとその別名、選択状態を削除します。CLI のファイルと環境変数は残ります。組み込みプロバイダーは削除できません。

## 保存先と復元方法

| CLI | JSON | ~/.ccswitch/ |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` → `env.ANTHROPIC_AUTH_TOKEN`, `env.ANTHROPIC_BASE_URL` | — |
| Codex | `~/.codex/auth.json` → `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `codex.env` |
| Gemini CLI | `~/.gemini/settings.json` → `security.auth.selectedType` | `active.env` → `GEMINI_API_KEY` |

Codex と Gemini のシェル関数は現在のシェルに環境変数を反映します。変更した起動ファイルを読み込む新しいシェルでも、表の環境変数ファイルが読み込まれます。コンテナや CI で Python を直接使う場合は `python3 ccsw.py claude glm` のようにツール名を指定します。Python 版と `ccswitch` は親シェルを直接変更できず、Codex と Gemini のキーを含む export 文を標準出力に書き出します。出力をログに残さず、ローカル設定を Git に、キーをイメージに含めないでください。

既存の CLI の JSON を上書きする前に、同じディレクトリに `.bak-YYYYmmdd-HHMMSS` 付きのコピーを作成します。JSON の解析に失敗した場合やルートがオブジェクトでない場合は `.corrupt-*` へのコピーを試みて停止します。復元時は現在のファイルを退避し、正常なバックアップを元のパスにコピーしてください。プロバイダーの記録、環境変数ファイル、現在のシェルは別途確認します。バックアップもキーと同様に保護してください。

[CONTRIBUTING](CONTRIBUTING.md) · [GitHub Issues](https://github.com/Boulea7/ccsw/issues) · [MIT © 2025 Boulea7](LICENSE)
