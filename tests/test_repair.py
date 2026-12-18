"""The repair engine: consent gate, span math, original-file
immutability, and post-repair receipts."""

from util import YamlCase
import os

import yamlproof as engine


class ConsentGateTests(YamlCase):

    def test_plan_without_yes_writes_nothing_and_exits_3(self):
        path = self.yaml("country: NO\n")
        code, out, err = self.cli("repair", path)
        self.assertEqual(code, 3)
        self.assertIn("Consent required", out)
        self.assertEqual(os.listdir(self.tmp), ["case.yaml"])

    def test_repair_with_yes_writes_new_file(self):
        path = self.yaml("country: NO\n")
        code, out, err = self.cli("repair", path, "--yes")
        self.assertIn("case.yaml.proof.yaml", out)
        out_path = path + ".proof.yaml"
        self.assertTrue(os.path.exists(out_path))
        with open(out_path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), 'country: "NO"\n')

    def test_repair_refuses_to_overwrite_original(self):
        path = self.yaml("country: NO\n")
        code, out, err = self.cli("repair", path, "--yes", "-o", path)
        self.assertEqual(code, 2)
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "country: NO\n")

    def test_clean_file_needs_no_repair(self):
        path = self.yaml('a: 1\nb: "NO"\n')
        code, out, err = self.cli("repair", path, "--yes")
        self.assertEqual(code, 0)
        self.assertIn("CLEAN", out)

    def test_refused_input_never_repaired(self):
        path = self.yaml("a: 1\n" * 3 + "x: \x00\n")
        code, out, err = self.cli("repair", path, "--yes")
        self.assertEqual(code, 2)
        self.assertIn("REFUSE", out)

    def test_unrepairable_findings_exit_4(self):
        path = self.yaml("a: 1\na: 2\n")
        code, out, err = self.cli("repair", path, "--yes")
        self.assertEqual(code, 4)
        self.assertIn("human decision", out)


class RepairSpanTests(YamlCase):

    def repair_text(self, body):
        res = engine.audit_text(body)
        repairer = engine.Repairer(body, res)
        ops = repairer.build()
        new_text, applied = repairer.apply()
        return new_text, ops, applied

    def test_coercion_quoting(self):
        new, ops, _ = self.repair_text("mode: 0644\n")
        self.assertEqual(new, 'mode: "0644"\n')
        self.assertEqual(ops[0].code, "YP-012")

    def test_truthy_quoting(self):
        new, _, _ = self.repair_text("country: NO\n")
        self.assertEqual(new, 'country: "NO"\n')

    def test_float_loss_quoting(self):
        new, _, _ = self.repair_text("version: 3.10\n")
        self.assertEqual(new, 'version: "3.10"\n')

    def test_key_trap_quoting(self):
        new, _, _ = self.repair_text("on: true\n")
        self.assertEqual(new, '"on": true\n')

    def test_tab_expansion(self):
        new, _, _ = self.repair_text("\ta: 1\n")
        self.assertEqual(new, "        a: 1\n")

    def test_tab_after_dash(self):
        new, _, _ = self.repair_text("list:\n  -\ta\n")
        self.assertEqual(new, "list:\n  - a\n")

    def test_exotic_indentation_replaced(self):
        new, _, _ = self.repair_text("\u00a0a: 1\n")
        self.assertEqual(new, " a: 1\n")

    def test_sibling_realignment(self):
        body = "a:\n  b: 1\n      c: 2\n"
        new, _, _ = self.repair_text(body)
        self.assertEqual(new, "a:\n  b: 1\n  c: 2\n")

    def test_colon_space_insertion(self):
        new, _, _ = self.repair_text("top: 1\nurl:http://x\n")
        self.assertEqual(new, "top: 1\nurl: http://x\n")

    def test_unclosed_quote_closed(self):
        new, _, _ = self.repair_text('msg: "never closes\n')
        self.assertEqual(new, 'msg: "never closes"\n')

    def test_unclosed_flow_closed(self):
        new, _, _ = self.repair_text("list: [a, b\n")
        self.assertEqual(new, "list: [a, b]\n")

    def test_nested_unclosed_flow_closed(self):
        new, _, _ = self.repair_text("m: {a: [1, 2\n")
        self.assertEqual(new, "m: {a: [1, 2]}\n")

    def test_control_byte_escaped(self):
        new, _, _ = self.repair_text("msg: hi\x01there\n")
        self.assertEqual(new, 'msg: "hi\\u0001there"\n')

    def test_reserved_indicator_quoted(self):
        new, _, _ = self.repair_text("shout: !important\n")
        self.assertEqual(new, 'shout: "!important"\n')

    def test_multiple_ops_same_line(self):
        new, _, applied = self.repair_text("top: 1\nport:0644\n")
        self.assertEqual(new, 'top: 1\nport: "0644"\n')
        self.assertEqual(len(applied), 2)

    def test_duplicate_key_left_to_human(self):
        body = "a: 1\na: 2\n"
        res = engine.audit_text(body)
        repairer = engine.Repairer(body, res)
        self.assertEqual(repairer.build(), [])

    def test_flow_trap_left_to_human(self):
        body = "addons: [on]\n"
        res = engine.audit_text(body)
        repairer = engine.Repairer(body, res)
        self.assertEqual(repairer.build(), [])
        self.assertTrue(any("flow" in s for s in repairer.skipped))

    def test_trailing_newline_preserved(self):
        new, _, _ = self.repair_text("a: NO\n")
        self.assertTrue(new.endswith("\n"))

    def test_crlf_endings_preserved(self):
        new, _, _ = self.repair_text("a: NO\r\nb: 2\r\n")
        self.assertEqual(new, 'a: "NO"\r\nb: 2\r\n')

    def test_bom_preserved(self):
        new, _, _ = self.repair_text("\ufeffa: NO\n")
        self.assertTrue(new.startswith("\ufeff"))
        self.assertIn('"NO"', new)

    def test_no_trailing_newline_preserved(self):
        new, _, _ = self.repair_text("a: NO")
        self.assertEqual(new, 'a: "NO"')

    def test_receipt_shows_before_after(self):
        body = "mode: 0644\ncountry: NO\n"
        path = self.yaml(body)
        code, out, err = self.cli("repair", path, "--yes")
        self.assertIn("before: CAUTION", out)
        self.assertIn("after: CLEAN", out)
        self.assertIn("ops applied: 2/2", out)


class OriginalUntouchedTests(YamlCase):

    def test_audit_never_modifies_input(self):
        import hashlib
        body = "mode: 0644\ncountry: NO\n"
        path = self.yaml(body)
        with open(path, "rb") as fh:
            before = hashlib.sha256(fh.read()).hexdigest()
        self.cli("audit", path, "--report-md",
                 os.path.join(self.tmp, "r.md"),
                 "--report-json", os.path.join(self.tmp, "r.json"))
        with open(path, "rb") as fh:
            after = hashlib.sha256(fh.read()).hexdigest()
        self.assertEqual(before, after)

    def test_repair_never_modifies_input(self):
        import hashlib
        path = self.yaml("mode: 0644\n")
        with open(path, "rb") as fh:
            before = hashlib.sha256(fh.read()).hexdigest()
        self.cli("repair", path, "--yes")
        with open(path, "rb") as fh:
            after = hashlib.sha256(fh.read()).hexdigest()
        self.assertEqual(before, after)

    def test_repaired_copy_reaudits_clean(self):
        path = self.yaml("mode: 0644\ncountry: NO\nversion: 3.10\n")
        self.cli("repair", path, "--yes")
        out_path = path + ".proof.yaml"
        code, out, err = self.cli("audit", out_path)
        self.assertEqual(code, 0)
        self.assertIn("CLEAN", out)
