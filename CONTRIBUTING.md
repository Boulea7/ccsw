# Contributing to ccsw

The Python CLI uses the standard library. There is no build step. Start with [ccsw.py](ccsw.py) for argument parsing, provider defaults, alias resolution and per-client writers. [bootstrap.sh](bootstrap.sh) installs the Bash and Zsh functions and loads saved exports.

## Check a change

Run these syntax checks from the repository root.

```bash
python3 -c 'import ast, pathlib; ast.parse(pathlib.Path("ccsw.py").read_text(encoding="utf-8"))'
bash -n bootstrap.sh
git diff --check
```

For a functional check, use a disposable directory and synthetic values. Copy only the script because it reads a sibling `.env.local` even when the home paths are overridden.

```bash
(
  set -eu
  sandbox=$(mktemp -d)
  cp ccsw.py "$sandbox/"
  cd "$sandbox"
  export CCSW_FAKE_HOME="$PWD" CCSW_HOME="$PWD/.ccswitch"
  export SAMPLE_TOKEN=fixture
  python3 ccsw.py add sample --claude-token '$SAMPLE_TOKEN' --claude-url https://example.com
  python3 ccsw.py alias demo sample
  python3 ccsw.py claude demo
  python3 ccsw.py show
  python3 -c 'import json; assert json.load(open(".claude/settings.json"))["env"]["ANTHROPIC_AUTH_TOKEN"] == "fixture"'
)
```

Expect Claude to show `sample` and the other clients to show `(none)`. For writer changes, check preservation of unrelated JSON fields, a missing variable, a second write with a backup, and invalid JSON in the disposable directory. For shell changes, test fresh installation and upgrades in a disposable home. The installer uses `HOME` directly and edits shell startup files. Never capture real Codex or Gemini exports in test logs.

## Pull requests

Describe the affected client, commands tested, expected file changes and any compatibility impact on existing aliases or saved configurations. Include only synthetic examples. Update the five linked [README editions](README.md) together for user-facing changes. The project uses the [MIT license](LICENSE).

Earlier roadmap ideas still open for discussion include PowerShell integration, an interactive provider picker and named groups of client settings.
