"""The command line: exit-code contract, reports, taxonomy, budgets,
and honest refusal paths."""

from util import YamlCase
import json
import os


class ExitCodeTests(YamlCase):

    def test_audit_clean_exit_0(self):
        path = self.yaml("a: 1\n")
        code, _, err = self.cli("audit", path)
        self.assertEqual(code, 0)

    def test_audit_findings_exit_1(self):
        path = self.yaml("a: NO\n")
        code, _, _ = self.cli("audit", path)
        self.assertEqual(code, 1)

    def test_audit_refuse_exit_2_on_binary(self):
        path = os.path.join(self.tmp, "case.yaml")
        with open(path, "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
        code, _, err = self.cli("audit", path)
        self.assertEqual(code, 2)
        self.assertIn("refuse", err)

    def test_audit_missing_file_exit_2(self):
        code, _, err = self.cli("audit", "no-such-file.yaml")
        self.assertEqual(code, 2)

    def test_audit_oversized_exit_2(self):
        path = os.path.join(self.tmp, "big.yaml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("a: 1\n" * (600 * 1024))
        code, _, err = self.cli("audit", path)
        self.assertEqual(code, 2)

    def test_audit_nul_byte_refuse(self):
        path = os.path.join(self.tmp, "case.yaml")
        with open(path, "wb") as fh:
            fh.write(b"a: 1\nb: \x00\n")
        code, out, _ = self.cli("audit", path)
        self.assertEqual(code, 2)
        self.assertIn("REFUSE", out)

    def test_version_flag(self):
        code, out, err = self.cli("--version")
        self.assertEqual(code, 0)
        self.assertIn("yamlproof 1.0.0", out)

    def test_codes_lists_24(self):
        code, out, err = self.cli("codes")
        self.assertEqual(code, 0)
        self.assertEqual(len(out.strip().splitlines()), 24)
        self.assertIn("YP-001 tab-indentation", out)
        self.assertIn("YP-024 exotic-unsupported", out)

    def test_unknown_command_exits_2(self):
        code, _, _ = self.cli("frobnicate")
        self.assertEqual(code, 2)


class ReportFileTests(YamlCase):

    def test_report_files_written(self):
        path = self.yaml("a: NO\n")
        md = os.path.join(self.tmp, "r.md")
        js = os.path.join(self.tmp, "r.json")
        code, out, _ = self.cli("audit", path, "-o", md,
                                "--report-json", js)
        self.assertTrue(os.path.exists(md))
        self.assertTrue(os.path.exists(js))
        with open(md, encoding="utf-8") as fh:
            md_text = fh.read()
        self.assertIn("YP-010", md_text)
        with open(js, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["tool"], "yamlproof")
        self.assertEqual(data["verdict"], "CAUTION")
        self.assertEqual(data["counts"]["by_code"], {"YP-010": 1})
        self.assertEqual(data["findings"][0]["loads_as"],
                         "bool False")

    def test_reports_are_deterministic(self):
        path = self.yaml("a: NO\nb: 0644\n")
        md1 = os.path.join(self.tmp, "r1.md")
        md2 = os.path.join(self.tmp, "r2.md")
        self.cli("audit", path, "-o", md1)
        self.cli("audit", path, "-o", md2)
        with open(md1, encoding="utf-8") as fh:
            one = fh.read()
        with open(md2, encoding="utf-8") as fh:
            two = fh.read()
        self.assertEqual(one, two)

    def test_json_schema_fields(self):
        path = self.yaml("a: [1, 2\n")
        js = os.path.join(self.tmp, "r.json")
        self.cli("audit", path, "--report-json", js)
        with open(js, encoding="utf-8") as fh:
            data = json.load(fh)
        for key in ("tool", "version", "path", "basename", "sha12",
                    "verdict", "risk", "coverage", "stats", "findings",
                    "counts", "security"):
            self.assertIn(key, data)
        self.assertEqual(data["verdict"], "BROKEN")

    def test_stdout_report_contains_findings(self):
        path = self.yaml("a: NO\n")
        code, out, _ = self.cli("audit", path)
        self.assertIn("YP-010", out)
        self.assertIn("loads as", out)
        self.assertIn("bool False", out)

    def test_empty_input_is_clean(self):
        path = self.yaml("")
        code, out, _ = self.cli("audit", path)
        self.assertEqual(code, 0)
        self.assertIn("CLEAN", out)
