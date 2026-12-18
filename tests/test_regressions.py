"""Regressions for every defect discovered while building and
adversarially probing yamlproof. Each test pins the original bug."""

from util import YamlCase

import yamlproof as engine


class BuildBugsRegressions(YamlCase):

    def test_no_dangling_syntax_error(self):
        """The morning draft had an implicit string concatenation
        outside parentheses - a SyntaxError on import."""
        import importlib
        spec = importlib.util.find_spec("yamlproof")
        self.assertIsNotNone(spec)

    def test_alias_value_does_not_skip_next_line(self):
        """The alias return used to be ln.no + 1, silently swallowing
        the line after an alias value."""
        body = "base: &b 1\ncopy: *b\nafter: NO\n"
        codes = self.codes(body)
        self.assertIn("YP-010", codes)

    def test_tag_without_value_does_not_crash(self):
        """'key: !!int' (tag, no value) reached parse_value with an
        empty rest and crashed with IndexError."""
        for body in ("k: !!int\n", "k: !!str\n", "k: !tag\n"):
            res = self.audit(body)
            self.assertIn(res.verdict,
                          ("CLEAN", "CAUTION", "BROKEN", "REFUSE"))

    def test_bom_line1_not_flagged_as_exotic(self):
        """A legal UTF-8 BOM on line 1 must not raise YP-008."""
        res = self.audit("\ufeffa: 1\n")
        self.assertEqual([f.code for f in res.findings], [])
        self.assertTrue(res.stats["bom"])

    def test_bom_midfile_still_flagged(self):
        res = self.audit("a: 1\n\u00a0b: 2\n")
        self.assertIn("YP-008", [f.code for f in res.findings])

    def test_tab_indentation_is_flagged(self):
        """Tab-indent lines were recorded but never flagged."""
        self.assertIn("YP-001", self.codes("\ta: 1\n"))

    def test_flow_traps_are_audited(self):
        """Coercion traps inside flow collections were skipped."""
        codes = self.codes("l: [on, 0644, 1:30]\n")
        for expected in ("YP-010", "YP-012", "YP-013"):
            self.assertIn(expected, codes)

    def test_flow_colon_inside_token_is_not_a_separator(self):
        """'1:30' inside a flow was split at its colon, hiding the
        sexagesimal trap."""
        self.assertIn("YP-013", self.codes("l: [1:30]\n"))

    def test_flow_mapping_keys_and_values(self):
        codes = self.codes("m: {mode: 0644, flag: no}\n")
        self.assertIn("YP-012", codes)
        self.assertIn("YP-010", codes)

    def test_dot_floats_classified(self):
        """'.5' and '.inf' fell through to 'str' because float()
        rejects the dotted forms."""
        self.assertEqual(engine.classify_plain(".5")[0], "alt-number")
        self.assertEqual(engine.classify_plain(".inf")[0],
                         "alt-number")
        self.assertEqual(engine.classify_plain(".nan")[0],
                         "alt-number")
        self.assertEqual(engine.classify_plain("-.inf")[0],
                         "alt-number")

    def test_sexagesimal_math(self):
        """The taxonomy text said 12:34:56 -> 45256; the true value
        is 45296."""
        self.assertEqual(engine.classify_plain("12:34:56"),
                         ("sexagesimal", "int 45296"))

    def test_misaligned_sibling_flagged_once(self):
        """parse_map re-consumed misaligned lines through a stale
        last_end, double-flagging YP-002 with two different targets."""
        body = "a:\n  b: 1\n      c: 2\n"
        res = self.audit(body)
        flags = [f for f in res.findings if f.code == "YP-002"]
        self.assertEqual(len(flags), 1)
        self.assertIn("block column is 2", flags[0].evidence)

    def test_insertion_and_quote_compose_on_one_line(self):
        """YP-003's inserted space and a coercion quote on the same
        line corrupted each other when ops applied in the wrong
        order."""
        res = self.audit("top: 1\nport:0644\n")
        repairer = engine.Repairer("top: 1\nport:0644\n", res)
        repairer.build()
        new_text, applied = repairer.apply()
        self.assertEqual(new_text, 'top: 1\nport: "0644"\n')

    def test_empty_value_scalar_does_not_shadow_tag_repair(self):
        """The empty guard scalar for 'key: !tag' was matched by the
        YP-016 repair, quoting an empty string."""
        res = self.audit("shout: !important\n")
        repairer = engine.Repairer("shout: !important\n", res)
        ops = repairer.build()
        new_text, _ = repairer.apply()
        self.assertEqual(new_text, 'shout: "!important"\n')

    def test_missing_closers_crossed_brackets_refused(self):
        """_missing_closers accepted ']' closing '{' - crossed
        brackets must be refused."""
        self.assertIsNone(engine._missing_closers("{a: 1]"))

    def test_missing_closers_matches_brackets(self):
        self.assertEqual(engine._missing_closers("[a, {b"), ["}", "]"])
        self.assertEqual(engine._missing_closers("{a"), ["}"])

    def test_yP003_only_in_mapping_context(self):
        """A lone plain document is not a mapping; the flag is
        scoped to mapping lines."""
        self.assertEqual(self.codes("url:http://x\n"), [])


class RobustnessRegressions(YamlCase):

    def test_comment_with_colon_not_a_trap(self):
        self.assertEqual(self.codes("a: 1 # note: NO\n"), [])

    def test_hash_glued_to_text_is_not_a_comment(self):
        self.assertEqual(self.codes("a: b#c\n"), [])

    def test_quoted_hash_inside_value(self):
        self.assertEqual(self.codes('a: "x # y"\n'), [])

    def test_nested_flow_quotes(self):
        body = 'a: ["x, y", z]\n'
        codes = self.codes(body)
        self.assertNotIn("YP-004", codes)
        self.assertNotIn("YP-005", codes)

    def test_deeply_nested_flow(self):
        body = "a: [[1, [2, [3]]], {b: [4]}]\n"
        codes = self.codes(body)
        self.assertNotIn("YP-005", codes)

    def test_multiline_flow_across_lines(self):
        body = "a: [1,\n   2,\n   3]\n"
        self.assertNotIn("YP-005", self.codes(body))

    def test_anchor_chains(self):
        self.assertEqual(self.codes("a: &x\n  b: 1\nc: *x\n"), [])

    def test_anchor_with_nested_block_is_not_null(self):
        """'a: &x' followed by a deeper block anchors that block;
        it is not an anchored null and must not flag YP-016/YP-002."""
        self.assertEqual(self.codes("a: &x\n  b: 1\n"), [])

    def test_tag_with_nested_block_is_not_null(self):
        self.assertEqual(self.codes("k: !!map\n  a: 1\n"), [])

    def test_key_with_internal_colon(self):
        """http://x: ok is a legal key with a colon inside."""
        self.assertEqual(self.codes("http://x: ok\n"), [])

    def test_list_of_maps(self):
        body = "items:\n  - name: a\n    val: 0644\n"
        self.assertIn("YP-012", self.codes(body))

    def test_list_of_flow_maps(self):
        body = "items:\n  - {name: a, mode: 0644}\n"
        self.assertIn("YP-012", self.codes(body))

    def test_block_scalar_with_trap_lines(self):
        body = "doc: |\n  country: NO\n"
        self.assertEqual(self.codes(body), [])

    def test_negative_and_signed_numbers(self):
        codes = self.codes("a: -1\nb: +1\nc: 42\n")
        # '-1' loads as -1: no visible mismatch; '+1' loads as 1.
        self.assertEqual(codes, ["YP-017"])

    def test_numbers_in_keys(self):
        self.assertIn("YP-012", self.codes("0644: mode\n"))

    def test_empty_string_value(self):
        self.assertEqual(self.codes('a: ""\n'), [])

    def test_single_quoted_escapes(self):
        self.assertEqual(self.codes("a: 'it''s'\n"), [])

    def test_double_quoted_escapes(self):
        self.assertEqual(self.codes('a: "line\\nbreak"\n'), [])

    def test_null_key_not_crash(self):
        res = self.audit("a:\n")
        self.assertEqual(res.verdict, "CAUTION")
