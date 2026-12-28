"""Exercise the Vooqi preset with synthetic keys in disposable directories."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class VooqiPresetTests(unittest.TestCase):
    def setUp(self):
        self.sandbox = tempfile.TemporaryDirectory(
            prefix="vooqi-fixture-", dir=str(Path(__file__).resolve().parent)
        )
        self.addCleanup(self.sandbox.cleanup)
        self.root = Path(self.sandbox.name)
        shutil.copy2(Path(__file__).resolve().parents[1] / "ccsw.py", self.root)
        # Do not inherit provider keys or load the checkout's .env.local.
        self.env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "WINDIR")
                    if key in os.environ}
        self.env.update(CCSW_FAKE_HOME=str(self.root),
                        CCSW_HOME=str(self.root / ".ccswitch"),
                        USERPROFILE=str(self.root),
                        PYTHONIOENCODING="utf-8")

    def write_json(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def read_json(self, name):
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def run_cli(self, *args, **keys):
        return subprocess.run(
            [sys.executable, str(self.root / "ccsw.py"), *args],
            cwd=str(self.root), env=dict(self.env, **keys),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding="utf-8", check=False,
        )

    def test_separate_keys_preserve_settings_and_skip_gemini(self):
        old_claude = {"theme": "dark", "env": {"KEEP": "yes", "API_TIMEOUT_MS": "999"}}
        old_codex = {"fixture_setting": True}
        self.write_json(".claude/settings.json", old_claude)
        self.write_json(".codex/auth.json", old_codex)
        gemini = self.write_json(".gemini/settings.json", {"fixture": "untouched"})
        gemini_before = gemini.read_bytes()
        result = self.run_cli("all", "vooqi", VOOQI_CLAUDE_API_KEY="fixture-claude",
                              VOOQI_CODEX_API_KEY="fixture-codex")
        self.assertEqual(result.returncode, 0, result.stderr)
        claude = self.read_json(".claude/settings.json")
        self.assertEqual(claude["theme"], "dark")
        self.assertEqual(claude["env"], {
            "KEEP": "yes", "ANTHROPIC_AUTH_TOKEN": "fixture-claude",
            "ANTHROPIC_BASE_URL": "https://vooqi.xyz",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        })
        self.assertEqual(self.read_json(".codex/auth.json"), {
            "fixture_setting": True, "OPENAI_API_KEY": "fixture-codex",
            "OPENAI_BASE_URL": "https://vooqi.xyz/v1",
        })
        self.assertEqual(gemini.read_bytes(), gemini_before)
        self.assertFalse((self.root / ".ccswitch/active.env").exists())
        store = self.read_json(".ccswitch/providers.json")
        self.assertEqual(store["active"], {"claude": "vooqi", "codex": "vooqi", "gemini": None})
        self.assertEqual(store["providers"]["vooqi"]["claude"]["token"], "$VOOQI_CLAUDE_API_KEY")
        self.assertEqual(store["providers"]["vooqi"]["codex"]["token"], "$VOOQI_CODEX_API_KEY")
        for name, before in [(".claude/settings.json", old_claude), (".codex/auth.json", old_codex)]:
            path = self.root / name
            backups = list(path.parent.glob(path.name + ".bak-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(json.loads(backups[0].read_text(encoding="utf-8")), before)
        self.assertIn("export OPENAI_API_KEY='fixture-codex'", result.stdout)
        self.assertNotIn("fixture-claude", result.stdout)

    def test_missing_keys_do_not_change_clients_or_selection(self):
        paths = [self.write_json(".claude/settings.json", {"fixture": 1}),
                 self.write_json(".codex/auth.json", {"fixture": 2})]
        before = [path.read_bytes() for path in paths]
        result = self.run_cli("all", "vooqi")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([path.read_bytes() for path in paths], before)
        self.assertFalse((self.root / ".ccswitch").exists())
        self.assertEqual(result.stdout, "")

    def test_existing_saved_vooqi_configuration_is_not_replaced(self):
        custom = {"claude": {"base_url": "https://fixture.invalid/claude", "token": "$FIXTURE_KEY"}}
        self.write_json(".ccswitch/providers.json", {"providers": {"vooqi": custom}})
        result = self.run_cli("claude", "vooqi", FIXTURE_KEY="fixture-custom")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read_json(".ccswitch/providers.json")["providers"]["vooqi"], custom)
        self.assertEqual(self.read_json(".claude/settings.json")["env"]["ANTHROPIC_AUTH_TOKEN"],
                         "fixture-custom")

    def test_invalid_client_json_is_backed_up_without_overwrite(self):
        path = self.root / ".claude/settings.json"
        path.parent.mkdir()
        path.write_bytes(b"{not-json")
        result = self.run_cli("claude", "vooqi", VOOQI_CLAUDE_API_KEY="fixture-claude")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(path.read_bytes(), b"{not-json")
        backups = list(path.parent.glob("settings.json.corrupt-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b"{not-json")
        self.assertFalse((self.root / ".ccswitch/providers.json").exists())


if __name__ == "__main__":
    unittest.main()
