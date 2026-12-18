# Changelog

All notable changes to yamlproof are documented here. The format
follows [Keep a Changelog](https://keepachangelog.com/) and the
project uses semantic versioning.

## [1.0.0] — 2026-12-18

### Added

- The 24-code finding taxonomy: structural breakage (YP-001 .. 009,
  019), YAML 1.1 silent coercion (YP-010 .. 018), injection-as-data
  and invisible key characters (YP-020, 021), and fail-closed meta
  codes (YP-022 .. 024).
- The tolerant line-based block parser: maps, sequences, same-line
  dash bodies (`- name: a`, `- - nested`), quoted and flow scalars
  across lines, block scalars, anchors/aliases/tags, multi-document
  files — with measured coverage rather than assumed coverage.
- The implicit-resolver classifier: truthy words, null forms,
  legacy octals, hex/binary/underscored numbers, sexagesimals,
  timestamps, dotted floats, float precision loss — each rendered
  with its "loads as" value.
- The consent-gated repair engine: span replacements merged by
  priority and applied right-to-left; quoting coercion traps,
  closing unclosed quotes/flows, realigning misaligned lines,
  expanding tabs, inserting missing spaces, escaping control bytes;
  explicit refusal to auto-edit decisions with two right answers.
- Deterministic Markdown and JSON reports with line:column evidence,
  credential masking in every surface, and a stable exit-code
  contract (0/1/2 audit, 3 consent, 4 unrepairable).
- CLI: `audit`, `repair` (plan / `--yes` apply + receipt), `codes`.
- 161 tests; committed example fixtures with byte-pinned reports and
  a repair receipt, replayed in CI.
