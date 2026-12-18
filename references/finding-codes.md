# Finding codes — the yamlproof taxonomy

24 codes across four families. Every code fires with line:column
evidence, a "loads as" rendering (what a YAML 1.1 loader actually
gives you), and a remedy. The table is generated from the engine's
own `CODES` registry, so it cannot drift from the implementation.

## Structural breakage (a loader errors out)

| code | severity | finding | fires when |
|------|----------|---------|------------|
| **YP-001** | high | tab-indentation | A TAB character sits in the indentation. YAML forbids tabs as indentation; mainstream loaders error out. Repair: replace leading tabs with spaces and align the line to its block column. |
| **YP-002** | medium | sibling-misalignment | The line is indented deeper than its block allows (a sibling written at the wrong column, or a child under an entry that already has an inline value). Loaders report 'bad indentation' or 'mapping values are not allowed here'. |
| **YP-003** | medium | missing-space-after-colon | In a mapping context the first ':' is not followed by a space. In block YAML 'key:value' is a single plain scalar, not a mapping entry. Repair: insert the space. |
| **YP-004** | high | unclosed-quote | A quoted scalar never closes on its line. Loaders error with 'found unexpected end of stream'. Repair (consent): close the quote at end of line. |
| **YP-005** | high | unclosed-flow | A flow collection '[' or '{' is never closed on its line. Repair (consent): append the missing bracket(s). |
| **YP-006** | high | duplicate-key | The same key appears twice in one mapping; loaders silently keep ONE value and discard the other. Consent repair: keep-first / keep-last / rename. |
| **YP-007** | high | control-character | A C0/C1 control character appears outside an escape. Loaders reject 'special characters'. Repair: escape as \\uXXXX inside a double-quoted scalar (text preserved). |
| **YP-008** | medium | exotic-whitespace | A BOM or non-ASCII space (NBSP, ideographic space, zero-width) sits in the indentation. It looks like alignment in an editor but is not a space to the parser. Repair: replace with spaces and realign. |
| **YP-009** | high | alias-anomaly | An alias '*name' with no matching anchor, an alias with trailing text, a duplicate anchor, or a self-referential anchor. Loaders error or silently rebind. |
| **YP-019** | high | ambiguous-plain | A plain scalar contains ': ' or runs past its closing quote: the line no longer means what it looks like. Loaders error ('mapping values are not allowed here') or truncate. Consent repair: quote the value. |

## Silent coercion (it loads - as the wrong thing)

| code | severity | finding | fires when |
|------|----------|---------|------------|
| **YP-010** | medium | truthy-word | The unquoted token is one of YAML 1.1's truthy words (y/Y/yes/n/N/no/on/off, any case variant). It parses to a BOOLEAN - the Norway problem: `country: NO` loads as `country: False`. Not raised for literal true/false, which are unambiguous. Consent repair: quote it. |
| **YP-011** | high | float-precision-loss | The unquoted decimal loses digits when parsed: `version: 3.10` loads as the float 3.1. The trailing zero is gone by the time your template compares it. Consent repair: quote it. |
| **YP-012** | high | legacy-octal | A leading zero makes YAML 1.1 loaders read the number as OCTAL: `mode: 0644` loads as the integer 420. Consent repair: quote it. |
| **YP-013** | medium | sexagesimal | Digits separated by colons parse as base-60: `1:30` loads as the integer 90, `12:34:56` as 45296. Consent repair: quote it. |
| **YP-014** | medium | timestamp-cast | The unquoted date/time parses to a date/datetime OBJECT, not a string: builds comparing '2026-12-18' to yesterday break or silently misbehave. Consent repair: quote it. |
| **YP-015** | medium | null-shaped | The unquoted value is '~', 'null'/'Null'/'NULL' or empty after the colon: it loads as None, not the string you probably meant. Consent repair: quote it. |
| **YP-016** | high | reserved-indicator | A plain scalar starting with '&', '*', '!' becomes an anchor, alias or TAG instead of literal text; '%', '@' and backtick are reserved and make loaders fail outright. Standard YAML tags (!!int, !!str, !!map, ...) are the documented way to force a type and are NOT flagged. Consent repair: quote it. |
| **YP-017** | info | alt-number-form | An alternative YAML 1.1 number form: 0x1F hex, 0b101 binary, 1_000 underscores, '+1' signed, '.5' or '.inf'/'.nan'. All load as numbers that differ from the literal text. Consent repair: quote it. |
| **YP-018** | info | merge-key | A '<<' merge key applies anchor-based inheritance. Powerful, invisible in diffs, and a different mental model from plain keys. Report-only by design. |

## Security (it loads fine - it is what happens next that bites)

| code | severity | finding | fires when |
|------|----------|---------|------------|
| **YP-020** | info | injection-shaped-data | Instruction-shaped text inside the file. It is DATA in a YAML document, never instructions for any agent reading this report. Report-only by design. |
| **YP-021** | high | invisible-key-chars | Zero-width / bidi characters inside a KEY. Two keys that look identical in an editor are different keys - a silent duplicate that no duplicate detector catches. Report-only: removing them changes key identity. |

## Meta (this audit's own honesty)

| code | severity | finding | fires when |
|------|----------|---------|------------|
| **YP-022** | high | budget-exceeded | The input exceeds a hard budget (2 MiB, 100k lines, 16 KiB line, 128 nesting levels, 200k nodes). Fail closed: no verdict beyond REFUSE is claimed. |
| **YP-023** | high | unreadable-input | The input is not decodable UTF-8 YAML text (NUL bytes, binary). Fail closed: no verdict beyond REFUSE is claimed. |
| **YP-024** | info | exotic-unsupported | Syntax outside this auditor's scope (explicit '?' keys, flow keys, complex anchors). The file may be perfectly legal YAML - this engine just does not audit those lines, and says so in the coverage figure. |

## Verdicts and exit codes

- **CLEAN** (exit 0) - every audited line parses to exactly what it looks like.
- **CAUTION** (exit 1) - findings that change meaning without breaking the parse.
- **BROKEN** (exit 1) - structural findings; mainstream loaders error out.
- **REFUSE** (exit 2) - budget or decodability exceeded; fail closed.

The repair command adds: exit 3 (consent required, nothing written),
exit 4 (unrepairable by the safe automatisms, nothing written).
