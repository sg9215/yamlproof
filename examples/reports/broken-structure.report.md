# yamlproof audit — `broken-structure.yaml`

- file: `examples/fixtures/broken-structure.yaml`
- sha12: `088e79670b74`
- verdict: **BROKEN** — risk 100/100 — coverage 100.0%
- findings: 8 (7 auto-repairable with consent)
- stats: 17 lines · 16 content · 1 documents · 24 scalars · 0 anchors

## Findings (8)

1. **YP-001** tab-indentation — high — L3:C1 — TAB in the indentation of this line
2. **YP-004** unclosed-quote — high — L9:C8 — unclosed "-quoted scalar
3. **YP-004** unclosed-quote — high — L10:C10 — unclosed '-quoted scalar
4. **YP-001** tab-indentation — high — L13:C2 — TAB after list dash
5. **YP-005** unclosed-flow — high — L14:C4 — unclosed flow collection ('[' never closes)
6. **YP-006** duplicate-key — high — L17:C2 — 'a' appears again; line 16 silently loses — loads as `later key wins`
7. **YP-002** sibling-misalignment — medium — L6:C6 — sibling at column 6 under an entry with an inline value; block column is 2
8. **YP-003** missing-space-after-colon — medium — L7:C3 — 'url:http://x' - first ':' lacks the following space

## Codes in this report

- **YP-001** tab-indentation (structure/high): A TAB character sits in the indentation. YAML forbids tabs as indentation; mainstream loaders error out. Repair: replace leading tabs with spaces and align the line to its block column.
- **YP-002** sibling-misalignment (structure/medium): The line is indented deeper than its block allows (a sibling written at the wrong column, or a child under an entry that already has an inline value). Loaders report 'bad indentation' or 'mapping values are not allowed here'.
- **YP-003** missing-space-after-colon (structure/medium): In a mapping context the first ':' is not followed by a space. In block YAML 'key:value' is a single plain scalar, not a mapping entry. Repair: insert the space.
- **YP-004** unclosed-quote (structure/high): A quoted scalar never closes on its line. Loaders error with 'found unexpected end of stream'. Repair (consent): close the quote at end of line.
- **YP-005** unclosed-flow (structure/high): A flow collection '[' or '{' is never closed on its line. Repair (consent): append the missing bracket(s).
- **YP-006** duplicate-key (structure/high): The same key appears twice in one mapping; loaders silently keep ONE value and discard the other. Consent repair: keep-first / keep-last / rename.

## Security notes

- YAML text is untrusted data: instruction-shaped content is flagged as data (YP-020), never followed.
- Credential-shaped values are masked in every surface of this report.
- This audit is read-only: the input file was not modified.
