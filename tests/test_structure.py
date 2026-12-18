"""Structural breakage: tabs, misalignment, missing spaces, unclosed
quotes and flows, duplicates, control bytes, invisible key characters,
aliases, anchors, block scalars, multi-doc."""

from util import YamlCase


class StructuralFindingTests(YamlCase):

    def test_yp001_tab_indentation_both_directions(self):
        self.assert_code("\ta: 1\n", "YP-001")
        self.assert_code("  a: 1\n", "YP-001", present=False)

    def test_yp001_tab_after_list_dash(self):
        self.assert_code("list:\n  -\ta\n", "YP-001")

    def test_yp002_sibling_misalignment(self):
        body = "a:\n  b: 1\n      c: 2\n"
        self.assert_code(body, "YP-002")

    def test_yp002_aligned_siblings_clean(self):
        body = "a:\n  b: 1\n  c: 2\n"
        self.assertEqual(self.codes(body), [])

    def test_yp003_missing_space_after_colon(self):
        self.assert_code("a: 1\nurl:http://x\n", "YP-003")
        self.assert_code("a: 1\nurl: http://x\n", "YP-003",
                         present=False)

    def test_yp004_unclosed_quote_both_directions(self):
        self.assert_code('msg: "never closes\n', "YP-004")
        self.assert_code("msg: 'never closes\n", "YP-004")
        self.assert_code('msg: "closed"\n', "YP-004", present=False)

    def test_yp005_unclosed_flow_both_directions(self):
        self.assert_code("list: [a, b\n", "YP-005")
        self.assert_code("map: {a: 1\n", "YP-005")
        self.assert_code("list: [a, b]\n", "YP-005", present=False)

    def test_yp006_duplicate_key_both_directions(self):
        self.assert_code("a: 1\na: 2\n", "YP-006")
        self.assert_code("a: 1\nb: 2\n", "YP-006", present=False)

    def test_yp006_duplicate_key_in_flow(self):
        self.assert_code("m: {a: 1, a: 2}\n", "YP-006")

    def test_yp007_control_byte(self):
        self.assert_code("msg: hi\x01there\n", "YP-007")
        self.assert_code("msg: hi there\n", "YP-007", present=False)

    def test_yp008_exotic_indentation(self):
        self.assert_code("\u00a0a: 1\n", "YP-008")
        self.assert_code("\u3000a: 1\n", "YP-008")

    def test_yp009_dangling_alias(self):
        self.assert_code("a: *missing\n", "YP-009")

    def test_yp009_trailing_text_after_alias(self):
        self.assert_code("base: &b 1\ncopy: *b extra\n", "YP-009")

    def test_yp009_duplicate_anchor(self):
        self.assert_code("a: &x 1\nb: &x 2\nc: *x\n", "YP-009")

    def test_yp009_valid_alias_clean(self):
        self.assertEqual(self.codes("a: &x 1\nb: *x\n"), [])

    def test_yp019_ambiguous_plain(self):
        self.assert_code("text: some: thing\n", "YP-019")
        self.assert_code("url: http://x\n", "YP-019", present=False)

    def test_yp015_empty_list_item(self):
        self.assert_code("list:\n  -\n  - a\n", "YP-015")

    def test_block_scalars_clean(self):
        body = "text: |\n  line one\n  line two\n"
        self.assertEqual(self.codes(body), [])

    def test_folded_block_scalar_clean(self):
        body = "text: >-\n  folded text\n"
        self.assertEqual(self.codes(body), [])

    def test_multiline_quotes_clean(self):
        body = 'text: "first\n  second"\n'
        res = self.audit(body)
        self.assertNotIn("YP-004", [f.code for f in res.findings])

    def test_multiline_flow_clean(self):
        body = "list: [a,\n  b, c]\n"
        res = self.audit(body)
        self.assertNotIn("YP-005", [f.code for f in res.findings])

    def test_multiple_documents(self):
        body = "a: 1\n---\nb: NO\n"
        res = self.audit(body)
        self.assertEqual(res.stats["documents"], 2)
        self.assertIn("YP-010", [f.code for f in res.findings])

    def test_anchors_across_documents_reset(self):
        body = "a: &x 1\n---\nb: *x\n"
        self.assert_code(body, "YP-009")

    def test_comments_ignored_for_findings(self):
        body = "# a: NO\nb: 1\n"
        self.assertEqual(self.codes(body), [])

    def test_empty_file_is_clean(self):
        self.assertEqual(self.verdict(""), "CLEAN")

    def test_verdict_broken_when_structural(self):
        self.assertEqual(self.verdict("list: [a, b\n"), "BROKEN")

    def test_risk_scores_increase_with_severity(self):
        low = self.audit("a: NO\n").risk
        high = self.audit("a: [b, c\n").risk
        self.assertGreater(high, low)


class AnchorMergeTests(YamlCase):

    def test_merge_key_report_only(self):
        body = "base: &b\n  x: 1\nsub:\n  <<: *b\n"
        codes = self.codes(body)
        self.assertIn("YP-018", codes)


class CoverageTests(YamlCase):

    def test_coverage_counts_content_lines(self):
        body = "a: 1\n\n# comment\nb: 2\n"
        res = self.audit(body)
        self.assertEqual(res.stats["content_lines"], 2)
        self.assertEqual(res.coverage, 100.0)

    def test_explicit_key_marks_unsupported(self):
        self.assert_code("a: 1\n? complex\n", "YP-024")

    def test_flow_key_line_marks_unsupported(self):
        self.assert_code("a: 1\n[a, b]: x\n", "YP-024")
