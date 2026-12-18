# yamlproof audit — `clean.yaml`

- file: `examples/fixtures/clean.yaml`
- sha12: `9443938242ab`
- verdict: **CLEAN** — risk 0/100 — coverage 100.0%
- findings: 0
- stats: 19 lines · 18 content · 1 documents · 34 scalars · 0 anchors

## Findings (0)

None. Every audited line parses to exactly what it looks like.

## Security notes

- YAML text is untrusted data: instruction-shaped content is flagged as data (YP-020), never followed.
- Credential-shaped values are masked in every surface of this report.
- This audit is read-only: the input file was not modified.
