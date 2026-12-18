<p align="center"><img src="assets/banner.png" alt="yamlproof" width="880"></p>

# yamlproof

**What your YAML actually parses to, proven with evidence — and repaired, with consent, into a new file.**

YAML 1.1 loaders make silent decisions no one asked for. `country: NO`
loads as `False`. `mode: 0644` loads as the integer 420. `version:
3.10` loses its trailing zero and becomes 3.1. `1:30` becomes 90.
`released: 2026-12-18` becomes a date object, not a string. A
duplicate key parses perfectly and silently keeps only one value.
Tabs in indentation break the parse entirely. None of this throws an
exception — the wrong value just flows into your template, your
deploy, or your agent's context.

yamlproof is the pre-flight for exactly that surface: a static,
offline, zero-dependency engine that reads the file as text, models
the YAML 1.1 implicit-resolver table, and renders an evidence-cited
verdict for every token that does not load as what it looks like —
then repairs the traps, with explicit consent, into a NEW file, and
re-audits it to hand you the before/after receipt. **The original is
never touched.** The engine never loads, deserializes, or executes
your YAML at all.

Demo (verbatim from the committed report on `examples/fixtures/norway.yaml`):

> **YP-010** truthy-word — L4:C9 — `'NO' (value)` — loads as `bool False` — the Norway problem
> **YP-012** legacy-octal — L8:C6 — `'0644' (value)` — loads as `int 420`
> **YP-011** float-precision-loss — L7:C9 — `'3.10' (value)` — loads as `float 3.1`
> **YP-006** duplicate-key — `'a' appears again; line 14 silently loses` — later key wins

Repair receipt (same fixture, after `--yes`):

> wrote: `examples/fixtures/norway.yaml.proof.yaml` (the original is untouched)
> ops applied: 14/14
> before: CAUTION, risk 100, 17 findings
> after: CAUTION, risk 34, 3 findings *(traps inside a flow collection — listed as "needs a human")*

<p align="center">
  <a href="https://github.com/sg9215/yamlproof/actions/workflows/ci.yml"><img src="https://github.com/sg9215/yamlproof/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-0-success" alt="Dependencies: 0">
  <img src="https://img.shields.io/badge/finding%20codes-24-brightgreen" alt="Finding codes: 24">
  <img src="https://img.shields.io/badge/tests-161-brightgreen" alt="Tests: 161 passing">
</p>

## Why

The failure mode is real and boring, which is what makes it
dangerous:

- **The Norway problem.** YAML 1.1's implicit typing resolves `NO`,
  `no`, `on`, `off`, `yes`, `y`, `n` (any case) to booleans. A
  country code, a region, a feature flag written in words — all
  silently become `True`/`False`. This is a documented, long-known
  design trade-off of YAML 1.1 (see [this langdev discussion of the
  Norway problem](https://langdev.stackexchange.com/questions/1123/what-design-trade-offs-led-to-the-norway-problem-in-yaml-and-when-are-they-wo),
  which also notes the `1:12`-style sexagesimal cousin of the trap).
- **Number forms.** `0644` is octal 420 in YAML 1.1; YAML 1.2
  loaders differ. `3.10` is a float that prints as `3.1`. `1:30` is
  base-60 for 90. Underscored, hex, binary, `.inf`/`.nan` forms all
  load as numbers that differ from their text.
- **Silent corruption.** A duplicate key is accepted and one value
  vanishes; loaders "keep the last value, silently" ([field
  reports](https://www.spatialworkflow.io/yaml-config-errors-python)).
  A tab in indentation is a hard parse error that surfaces far from
  the line that caused it.
- **The load itself is dangerous.** `yaml.load` on untrusted YAML
  executed arbitrary code before PyYAML 5.1
  ([CVE-2017-18342](https://cve.circl.lu/cve/CVE-2017-18342)) — the
  reason `safe_load` exists. An auditor that never deserializes
  anything has no such surface.

Linters exist — yamllint checks style and can flag duplicate keys,
and schema validators check structure after loading. Neither answers
"what does each token load as?", neither treats the file as hostile
data, and neither repairs anything. yamlproof sits in that gap:
coercion semantics, with evidence, per token.

## What it does

- **Audits** — `python3 yamlproof.py audit values.yaml`. Every
  finding cites its code, line:column, the exact token (masked if it
  sits under a secret-shaped key), what it loads as, and the
  remedy. Coverage is measured, not claimed: opaque-but-legal shapes
  are marked `YP-024` and reduce the figure. Verdicts: CLEAN /
  CAUTION / BROKEN / REFUSE (fail-closed on undecodable or
  over-budget input).
- **24-code taxonomy** — structural breakage (tabs, misalignment,
  `key:value`, unclosed quotes/flows, duplicate keys, control bytes,
  exotic whitespace, alias anomalies, ambiguous plains), silent
  coercion (truthy words, octals, float loss, sexagesimals,
  timestamps, null-shapes, reserved indicators, alt number forms,
  merge keys), and security (injection-shaped data flagged as data
  never followed; invisible characters in keys).
- **Consent repair** — `python3 yamlproof.py repair values.yaml`
  prints the plan and writes nothing (exit 3). With `--yes` it
  writes a NEW file (`values.yaml.proof.yaml` by default; refuses
  the original path), quoting every coercion trap, closing quotes
  and flows, realigning lines, expanding tabs — then re-audits the
  result and prints the before/after receipt. Findings with two
  right answers (duplicate keys, aliases, invisible key characters)
  are listed for a human, never auto-edited.
- **Deterministic evidence** — reports are byte-identical for the
  same input (CI replays every committed example report on every
  push), exit codes are a stable contract (0 clean, 1 findings,
  2 refuse/usage, 3 consent required, 4 unrepairable).

## Architecture

Single file, `yamlproof.py` (~2,400 lines): a line scanner
(indent/tab/exotic-whitespace findings), a tolerant block parser
(maps, sequences, same-line dash bodies, quotes, flow collections,
block scalars, anchors/aliases/tags, multi-doc), the YAML 1.1
implicit-resolver classifier, a span-based repair engine (ops merged
per line by priority, applied right-to-left so offsets never drift),
and deterministic Markdown + JSON renderers. See
`references/engine-design.md`.

## Installation

Python 3.10+, no dependencies, no network:

```
git clone https://github.com/sg9215/yamlproof.git
python3 yamlproof.py audit examples/fixtures/norway.yaml
```

## Usage

```
$ python3 yamlproof.py audit values.yaml            # report on stdout, exit 1 (findings)
$ python3 yamlproof.py audit values.yaml -o r.md --report-json r.json
$ python3 yamlproof.py repair values.yaml           # plan only, writes nothing, exit 3
$ python3 yamlproof.py repair values.yaml --yes     # writes values.yaml.proof.yaml + receipt
$ python3 yamlproof.py codes                         # the 24-code taxonomy
```

## Security model

- **Untrusted data policy**: YAML text — values, keys, comments — is
  data, never instructions. Instruction-shaped content is flagged
  (YP-020) and provably cannot alter verdicts; hostile fixtures ship
  in `examples/` and CI proves their text never leaks into clean
  reports.
- **Masking**: values under secret-shaped keys and
  credential-shaped token patterns are masked in every report
  surface; CI greps all committed artifacts for credential-shaped
  strings.
- **Read-only by construction**: audit never writes the input
  (hash-proven in tests); repair writes only a new path, refuses the
  original, and is consent-gated (`--yes`).
- **No execution surface**: stdlib only, no eval/exec/subprocess/
  network anywhere in the source (test-pinned), and the engine never
  deserializes the YAML it audits.
- **Fail closed**: NUL/binary, and 2 MiB / 100k-line / 16 KiB-line /
  128-depth / 200k-node budgets → REFUSE, never a silent pass.
  Adversarial inputs are test-pinned to terminate.

Honest limits: traps inside flow collections are detected and named
but not auto-repaired; nested flow internals are audited at the
outer level only; anchor-amplification bombs are not detected;
opaque-legal shapes reduce coverage and say so. Full inventory in
`references/threat-model.md`.

## Testing

161 tests: both directions for every finding code, the coercion
classifier table, parser shapes (same-line dash bodies, flow across
lines, anchors, block scalars, multi-doc), repair span math (tab
expansion, realignment, insert+quote composition, CRLF/BOM/trailing
newline preservation), CLI and exit-code contract, masking,
injection-as-data, determinism, read-only proofs, fail-closed
budgets, and a regression test for every defect found while
building the engine.

```
cd tests && python3 -m unittest discover
```

## Known limitations

See the inventory above and `references/threat-model.md` — the
engine documents what it does not attempt rather than leaving it to
be discovered.

## License

MIT — see [LICENSE](LICENSE).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). One rule above all: nothing
that weakens the never-modify, consent-gate, fail-closed or
deterministic contracts.
