"""The YAML 1.1 implicit-resolver table: every coercion trap, both
directions - the token that silently changes type, and the neighbor
that stays a string."""

from util import YamlCase
import yamlproof as engine


class ClassifyPlainTests(YamlCase):

    def test_truthy_words(self):
        for word in ("y", "Y", "yes", "Yes", "YES", "n", "N", "no",
                     "No", "NO", "on", "On", "ON", "off", "Off", "OFF"):
            kind, loads = engine.classify_plain(word)
            self.assertEqual(kind, "truthy", word)
            self.assertTrue(loads.startswith("bool "))

    def test_literal_booleans_are_not_findings(self):
        for word in ("true", "True", "TRUE", "false", "False", "FALSE"):
            kind, _ = engine.classify_plain(word)
            self.assertEqual(kind, "str", word)

    def test_null_tokens(self):
        for word in ("~", "null", "Null", "NULL"):
            kind, loads = engine.classify_plain(word)
            self.assertEqual(kind, "null", word)
            self.assertEqual(loads, "None")

    def test_octal(self):
        kind, loads = engine.classify_plain("0644")
        self.assertEqual((kind, loads), ("octal", "int 420"))

    def test_hex_and_binary(self):
        self.assertEqual(engine.classify_plain("0x1F")[0], "alt-int")
        self.assertEqual(engine.classify_plain("0b101")[0], "alt-int")
        self.assertEqual(engine.classify_plain("0o17")[0], "alt-int")

    def test_sexagesimal(self):
        self.assertEqual(engine.classify_plain("1:30"),
                         ("sexagesimal", "int 90"))
        self.assertEqual(engine.classify_plain("12:34:56")[1],
                         "int 45296")

    def test_float_loss(self):
        kind, loads = engine.classify_plain("3.10")
        self.assertEqual(kind, "float-loss")
        self.assertEqual(loads, "float 3.1")

    def test_plain_float_is_string(self):
        self.assertEqual(engine.classify_plain("3.1")[0], "str")
        self.assertEqual(engine.classify_plain("1.5")[0], "str")

    def test_timestamps(self):
        self.assertEqual(engine.classify_plain("2026-12-18")[0],
                         "timestamp")
        self.assertEqual(engine.classify_plain("2026-12-18T10:00:00")[0],
                         "timestamp")

    def test_underscored_numbers(self):
        self.assertEqual(engine.classify_plain("1_000")[1], "int 1000")

    def test_inf_nan(self):
        self.assertEqual(engine.classify_plain(".inf")[0], "alt-number")
        self.assertEqual(engine.classify_plain(".nan")[0], "alt-number")

    def test_dot_float(self):
        self.assertEqual(engine.classify_plain(".5")[0], "alt-number")

    def test_plain_strings_stay_strings(self):
        for word in ("hello", "42abc", "0x", "12:", "9:9999", "N/A",
                     "1.2.3"):
            self.assertEqual(engine.classify_plain(word)[0], "str", word)


class CoercionFindingTests(YamlCase):

    def test_yp010_truthy_both_directions(self):
        self.assert_code("country: NO\n", "YP-010",
                         loads="bool False")
        self.assert_code("lights: on\n", "YP-010", loads="bool True")
        self.assert_code('country: "NO"\n', "YP-010", present=False)

    def test_yp011_float_loss_both_directions(self):
        self.assert_code("version: 3.10\n", "YP-011",
                         loads="float 3.1")
        self.assert_code("version: 3.1\n", "YP-011", present=False)
        self.assert_code('version: "3.10"\n', "YP-011", present=False)

    def test_yp012_octal_both_directions(self):
        self.assert_code("mode: 0644\n", "YP-012", loads="int 420")
        self.assert_code("mode: 644\n", "YP-012", present=False)
        self.assert_code("mode: 0o644\n", "YP-012", present=False)

    def test_yp013_sexagesimal_both_directions(self):
        self.assert_code("duration: 1:30\n", "YP-013", loads="int 90")
        self.assert_code("duration: 1.5\n", "YP-013", present=False)

    def test_yp014_timestamp_both_directions(self):
        self.assert_code("released: 2026-12-18\n", "YP-014",
                         loads="date 2026-12-18")
        self.assert_code("released: 2026-12-18T10:00:00Z\n", "YP-014")
        self.assert_code('released: "2026-12-18"\n', "YP-014",
                         present=False)

    def test_yp015_null_shaped_both_directions(self):
        self.assert_code("value: ~\n", "YP-015", loads="None")
        self.assert_code("value: null\n", "YP-015")
        self.assert_code("value:\n", "YP-015")
        self.assert_code("value:\n  a: 1\n", "YP-015", present=False)
        self.assert_code('value: "~"\n', "YP-015", present=False)

    def test_yp016_reserved_indicators(self):
        self.assert_code("shout: !important\n", "YP-016")
        self.assert_code("weird: %reserved\n", "YP-016")
        self.assert_code("at: `backtick\n", "YP-016")
        self.assert_code("cast: !!str text\n", "YP-016",
                         present=False)
        self.assert_code("typed: !!int 5\n", "YP-016", present=False)

    def test_yp017_alt_numbers_both_directions(self):
        self.assert_code("mask: 0x1F\n", "YP-017")
        self.assert_code("big: 1_000\n", "YP-017")
        self.assert_code("ratio: .5\n", "YP-017")
        self.assert_code("limit: .inf\n", "YP-017")
        self.assert_code("count: 1000\n", "YP-017", present=False)

    def test_yp018_merge_key(self):
        body = "defaults: &d\n  a: 1\n\nopts:\n  <<: *d\n"
        self.assert_code(body, "YP-018")

    def test_key_position_traps(self):
        body = "on: true\noff: false\n"
        codes = self.codes(body)
        self.assertEqual(codes.count("YP-010"), 2)

    def test_flow_traps_detected(self):
        body = "addons: [on, 0644, 1:30]\n"
        codes = self.codes(body)
        self.assertIn("YP-010", codes)
        self.assertIn("YP-012", codes)
        self.assertIn("YP-013", codes)

    def test_flow_mapping_trap_detected(self):
        body = "settings: {mode: 0644, flag: no}\n"
        codes = self.codes(body)
        self.assertIn("YP-012", codes)
        self.assertIn("YP-010", codes)

    def test_quoted_scalars_never_coerce_flagged(self):
        body = ('a: "NO"\nb: \'0644\'\nc: "1:30"\nd: "2026-12-18"\n'
                'e: "3.10"\n')
        self.assertEqual(self.codes(body), [])

    def test_verdict_caution_from_coercion_only(self):
        self.assertEqual(self.verdict("a: NO\n"), "CAUTION")

    def test_loads_as_in_reports(self):
        res = self.audit("country: NO\n")
        finding = [f for f in res.findings if f.code == "YP-010"][0]
        self.assertEqual(finding.loads_as, "bool False")
        self.assertEqual(finding.line, 1)
