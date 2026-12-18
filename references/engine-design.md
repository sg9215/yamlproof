# Engine design

yamlproof answers one question with evidence: **what does this YAML
actually load as?** It is a tolerant, line-based block parser that
audits as it parses - not a validating YAML implementation. It never
executes a loader on your file, never touches the file, and never
needs a network.

## Why not just call a loader?

Because a loader answers "did it parse?" - not "does what it parsed
match what a human sees in the editor". `country: NO` parses
perfectly, to `country: False`. A duplicate key parses perfectly,
keeping one value silently. The failure is not an exception; it is a
wrong value flowing into a template, a deploy, or an agent's
context. Auditing means modeling the coercion rules themselves
(the YAML 1.1 implicit resolver table), not observing one loader's
output.

## Pipeline

```
raw bytes
  └─ read (2 MiB cap, UTF-8 decode)          REFUSE → YP-023
      └─ scan_lines: indent, tabs, exotic ws YP-001 / YP-008 / YP-022
          └─ global control-byte sweep       YP-007
              └─ tolerant block parser       YP-002..009, 019, 024
                  ├─ _split_key              keys vs values vs items
                  ├─ parse_value             quotes, flow, block scalars
                  ├─ parse_dash_item         same-line list bodies
                  └─ classify_plain          the coercion table
                          └─ findings: code, line:col, evidence,
                             loads_as, remedy
```

## The coercion classifier

`classify_plain(text)` reproduces the YAML 1.1 implicit-resolver
table: truthy words (y/Y/yes/no/on/off in any case), `~`/null forms,
legacy octals (`0644`), hex/binary/underscored numbers, sexagesimal
integers and floats (`1:30` → 90), dates and datetimes, dotted
floats (`.5`, `.inf`, `.nan`), and float precision loss (`3.10` →
3.1). Each match returns both a kind and a human-readable "loads
as" rendering that goes into the report. Quoted scalars (single or
double), block scalars, and tagged values are exempt by style: only
plain, unquoted tokens can silently change type.

## The tolerant block parser

The parser is a line-based state machine over block structure:

- **Line model** - every physical line gets its indent (character
  count), content, and kind (blank / comment / docsep / content).
  Tabs and exotic whitespace in the indent are recorded as findings
  before parsing starts, so the parser itself only ever sees space-
  indented content.
- **Blocks** - `parse_map` / `parse_seq` walk content lines at a
  fixed indent, breaking on dedent and flagging deeper lines as
  misalignments (YP-002) with their recorded target column.
- **Entries** - `parse_entry` splits key/value with a quote-aware,
  comment-aware scanner; `key:value` without the space is repaired
  into a key/value split on the fly (YP-003) and then audited as the
  entry it obviously meant to be.
- **Same-line list bodies** - `- name: a` (map on a dash line),
  `- - nested` (dash chains), and `- {flow}` are consumed by
  `parse_dash_item` without re-reading the line, so nested shapes
  terminate instead of recursing on the same position.
- **Values** - quotes close on their line or across lines (unclosed
  quotes are findings, not crashes); flow collections are balanced
  quote-aware across lines; block scalars consume their body;
  anchors/aliases/tags are checked against the anchor table.
- **Coverage** - every content line the parser actually interpreted
  is marked covered; opaque-but-legal shapes (explicit keys, flow
  keys) are marked YP-024 and show up as reduced coverage. The
  report's coverage figure is therefore a measurement, not a claim.

## The repair engine

Repairs are computed from the audit of the ORIGINAL text and applied
to produce a NEW document - the original is never written.

- Every finding with a safe automatism becomes a `RepairOp`: a
  (start, end, replacement) span on one original raw line. Coercion
  traps become quoted scalars (the string you see is the string you
  get); tabs expand to 8-column stops; misaligned siblings realign to
  their recorded block column; `key:value` gets its space; unclosed
  quotes and flows close at end of line; control bytes escape as
  \\uXXXX inside a newly quoted scalar.
- Ops on one line are merged with overlap resolution by priority
  (realign > tab-expand > exotic-space), then applied right-to-left
  so offsets never drift. Insertions compose with span replacements
  on the same line deterministically.
- Findings that need a human decision - duplicate keys (keep-first /
  keep-last / rename), dangling aliases, invisible characters in
  keys, traps inside flow collections - are listed as "needs a
  human", never auto-edited.
- The exit-code contract keeps consent honest: without `--yes` the
  plan is printed and exit 3 is returned with nothing written. With
  `--yes` the repaired copy is written to a NEW path (default
  `<file>.proof.yaml`; the original path is refused), then the
  repaired copy is re-audited and the receipt shows before/after
  verdicts and every residual finding.

## Determinism and budgets

- No timestamps, no randomness, no locale, no absolute paths in
  reports; dict iteration order is insertion order; findings are
  sorted by (severity, line, col, code). Two runs on the same bytes
  are byte-identical, which CI proves on every push.
- Inputs are bounded and enforced fail-closed: 2 MiB total, 100k
  lines, 16 KiB per line, 128 nesting levels, 200k nodes, 400
  findings. Exceeding any budget returns REFUSE with nothing
  written.

## What the engine deliberately does not do

- It does not load, validate, or execute YAML; it audits text.
- It does not follow instructions found in the file (see
  threat-model.md).
- It does not auto-repair decisions with two right answers
  (duplicates, aliases, invisible key characters).
- It does not audit inside nested flow collections beyond the outer
  level, quote traps inside flow context, or detect anchor-amplification
  bombs - these are documented limitations, not silent gaps.
