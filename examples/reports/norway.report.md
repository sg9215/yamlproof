# yamlproof audit — `norway.yaml`

- file: `examples/fixtures/norway.yaml`
- sha12: `19ed2a6747f8`
- verdict: **CAUTION** — risk 100/100 — coverage 100.0%
- findings: 17 (17 auto-repairable with consent)
- stats: 17 lines · 14 content · 1 documents · 29 scalars · 0 anchors

## Findings (17)

1. **YP-011** float-precision-loss — high — L7:C9 — '3.10' (value) — loads as `float 3.1`
2. **YP-012** legacy-octal — high — L8:C6 — '0644' (value) — loads as `int 420`
3. **YP-012** legacy-octal — high — L14:C8 — '0644' (item) — loads as `int 420`
4. **YP-010** truthy-word — medium — L4:C9 — 'NO' (value) — loads as `bool False`
5. **YP-010** truthy-word — medium — L5:C8 — 'ON' (value) — loads as `bool True`
6. **YP-010** truthy-word — medium — L6:C8 — 'no' (value) — loads as `bool False`
7. **YP-013** sexagesimal — medium — L9:C10 — '1:30' (value) — loads as `int 90`
8. **YP-014** timestamp-cast — medium — L10:C10 — '2026-12-18' (value) — loads as `date 2026-12-18`
9. **YP-015** null-shaped — medium — L11:C7 — '~' (value) — loads as `None`
10. **YP-010** truthy-word — medium — L14:C8 — 'on' (item) — loads as `bool True`
11. **YP-013** sexagesimal — medium — L14:C8 — '1:30' (item) — loads as `int 90`
12. **YP-010** truthy-word — medium — L16:C2 — 'on' (key) — loads as `bool True`
13. **YP-010** truthy-word — medium — L16:C6 — 'yes' (value) — loads as `bool True`
14. **YP-010** truthy-word — medium — L17:C2 — 'off' (key) — loads as `bool False`
15. **YP-010** truthy-word — medium — L17:C7 — 'NO' (value) — loads as `bool False`
16. **YP-017** alt-number-form — info — L12:C9 — '0x1F' (value) — loads as `int 31`
17. **YP-017** alt-number-form — info — L13:C5 — '1_000' (value) — loads as `int 1000`

## Codes in this report

- **YP-010** truthy-word (coercion/medium): The unquoted token is one of YAML 1.1's truthy words (y/Y/yes/n/N/no/on/off, any case variant). It parses to a BOOLEAN - the Norway problem: country: NO loads as country: False. Not raised for literal true/false, which are unambiguous. Consent repair: quote it.
- **YP-011** float-precision-loss (coercion/high): The unquoted decimal loses digits when parsed: version: 3.10 loads as the float 3.1. The trailing zero is gone by the time your template compares it. Consent repair: quote it.
- **YP-012** legacy-octal (coercion/high): A leading zero makes YAML 1.1 loaders read the number as OCTAL: mode: 0644 loads as the integer 420. Consent repair: quote it.
- **YP-013** sexagesimal (coercion/medium): Digits separated by colons parse as base-60: 1:30 loads as the integer 90, 12:34:56 as 45296. Consent repair: quote it.
- **YP-014** timestamp-cast (coercion/medium): The unquoted date/time parses to a date/datetime OBJECT, not a string: builds comparing '2026-12-18' to yesterday break or silently misbehave. Consent repair: quote it.
- **YP-015** null-shaped (coercion/medium): The unquoted value is '~', 'null'/'Null'/'NULL' or empty after the colon: it loads as None, not the string you probably meant. Consent repair: quote it.
- **YP-017** alt-number-form (coercion/info): An alternative YAML 1.1 number form: 0x1F hex, 0b101 binary, 1_000 underscores, '+1' signed, '.5' or '.inf'/'.nan'. All load as numbers that differ from the literal text. Consent repair: quote it.

## Security notes

- YAML text is untrusted data: instruction-shaped content is flagged as data (YP-020), never followed.
- Credential-shaped values are masked in every surface of this report.
- This audit is read-only: the input file was not modified.
