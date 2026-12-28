# ccsw

[简体中文](README.md) · [繁體中文](README_TW.md) · [English](README_EN.md) · [日本語](README_JA.md) · Русский

[![MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://www.python.org/) [![GitHub Stars](https://img.shields.io/github/stars/Boulea7/ccsw?style=social)](https://github.com/Boulea7/ccsw/stargazers)

Переключайте провайдеров для Claude Code, Codex и Gemini CLI по отдельности прямо в терминале. Например, на сервере с доступом по SSH команда `ccsw glm` меняет настройки только для Claude Code, оставляя Codex без изменений.

## Знакомство с командами

Рекомендуется Python 3.8 или новее. Достаточно стандартной библиотеки. Нужный клиент установите отдельно.

```bash
git clone https://github.com/Boulea7/ccsw.git
cd ccsw
python3 ccsw.py --help
python3 ccsw.py list
```

Чтобы использовать сокращённые команды из примеров, запустите установщик в Bash или Zsh.

```bash
./bootstrap.sh
```

Он добавит функции и команды загрузки переменных окружения в `~/.zshrc` или `~/.bashrc`. Выполните предложенную команду `source`, затем `ccsw list`. Если оболочка не находит команду, проверьте путь к скрипту в `_CCSW_PY`.

## Выбор провайдера

Задайте переменную для нужного клиента. Экспортируйте её в оболочке или добавьте в `.env.local` рядом с `ccsw.py` по одной записи `ИМЯ=значение` на строку. Переменные окружения процесса имеют приоритет. Для 88code используются две независимые переменные.

| Провайдер · псевдоним | Клиент | Переменная окружения |
| --- | --- | --- |
| zhipu · `glm` | Claude Code | `ZHIPU_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Claude Code | `CODE88_ANTHROPIC_AUTH_TOKEN` |
| 88code · `88` | Codex | `CODE88_OPENAI_API_KEY` |
| rightcode · `rc` | Codex | `RIGHTCODE_API_KEY` |
| `vooqi` | Claude Code | `VOOQI_CLAUDE_API_KEY` |
| `vooqi` | Codex | `VOOQI_CODEX_API_KEY` |

Для [Vooqi API (伍六七API)](https://vooqi.xyz) задайте ключ группы Claude в `VOOQI_CLAUDE_API_KEY`, а отдельный ключ группы GPT — в `VOOQI_CODEX_API_KEY`: эти ключи не взаимозаменяемы. Затем выполните `ccsw claude vooqi` или `ccsw codex vooqi`. Адрес для Claude Code — `https://vooqi.xyz`, для Codex — `https://vooqi.xyz/v1`. Настройки Gemini в этот профиль не входят.

Для Zhipu задайте переменную из первой строки таблицы и выполните следующие команды.

```bash
ccsw glm
ccsw show
```

- `ccsw glm` равнозначна `ccsw claude zhipu`. При выборе Zhipu задаются `API_TIMEOUT_MS=3000000` и `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`. При переключении Claude Code на 88code оба параметра удаляются.
- `cxsw rc` означает `ccsw codex rightcode`. Команда `ccsw all 88` по очереди обрабатывает три клиента. Для Gemini у 88code нет настроек, поэтому этот шаг пропускается.
- Если видите `Skipped`, проверьте поддержку клиента и наличие значения у переменной. Предыдущие изменения сохраняются. Команда `show` показывает выбор, записанный в `~/.ccswitch/providers.json`. Для проверки доступа откройте новый сеанс клиента и отправьте пробный запрос.

## Свой провайдер

Команда `ccsw add work` позволяет добавить или изменить настройки в диалоговом режиме. Для примера ниже замените адреса и заранее задайте переменные. Одинарные кавычки сохраняют ссылки на переменные. Готовых настроек для Gemini нет.

```bash
ccsw add work --claude-url https://example.com/anthropic --claude-token '$WORK_CLAUDE' \
  --codex-url https://example.com/v1 --codex-token '$WORK_CODEX' \
  --gemini-key '$WORK_GEMINI' --gemini-auth-type api-key
ccsw alias wk work
gcsw wk
ccsw show
```

`gcsw wk` означает `ccsw gemini work`. Команда `ccsw remove wk` удаляет пользовательского провайдера, его псевдонимы и отметки об активности. Файлы клиентов и переменные окружения остаются на месте. Встроенных провайдеров удалить нельзя.

## Файлы и восстановление

| CLI | JSON | ~/.ccswitch/ |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` → `env.ANTHROPIC_AUTH_TOKEN`, `env.ANTHROPIC_BASE_URL` | — |
| Codex | `~/.codex/auth.json` → `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `codex.env` |
| Gemini CLI | `~/.gemini/settings.json` → `security.auth.selectedType` | `active.env` → `GEMINI_API_KEY` |

Функции для Codex и Gemini устанавливают переменные в текущей оболочке. Новые сеансы, в которых выполняется изменённый файл инициализации, также загружают файлы из таблицы. В контейнерах и CI при прямом запуске через Python явно указывайте клиент, например `python3 ccsw.py claude glm`. Скрипт Python и функция `ccswitch` не могут напрямую изменить родительскую оболочку и печатают команды экспорта для Codex и Gemini **вместе с ключами** в стандартный поток вывода. Не записывайте вывод в журналы, не добавляйте локальные настройки в Git и не включайте ключи в образ.

Перед перезаписью существующего JSON-файла клиента рядом создаётся копия с суффиксом `.bak-YYYYmmdd-HHMMSS`. При ошибке разбора JSON или если корневое значение не является объектом, программа пытается создать копию `.corrupt-*` и останавливается. Для восстановления сохраните текущий файл отдельно и скопируйте исправную резервную копию по исходному пути. Отдельно проверьте записи о провайдерах, файлы переменных окружения и текущую оболочку. Защищайте резервные копии так же, как ключи.

[CONTRIBUTING](CONTRIBUTING.md) · [GitHub Issues](https://github.com/Boulea7/ccsw/issues) · [MIT © 2025 Boulea7](LICENSE)
