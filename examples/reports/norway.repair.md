# yamlproof repair plan — `norway.yaml`

Consent required: nothing is written until you re-run with --yes.

1. **YP-010** L4:C9 — quote 'NO' so it loads as the string you see
2. **YP-010** L5:C8 — quote 'ON' so it loads as the string you see
3. **YP-010** L6:C8 — quote 'no' so it loads as the string you see
4. **YP-011** L7:C9 — quote '3.10' so it loads as the string you see
5. **YP-012** L8:C6 — quote '0644' so it loads as the string you see
6. **YP-013** L9:C10 — quote '1:30' so it loads as the string you see
7. **YP-014** L10:C10 — quote '2026-12-18' so it loads as the string you see
8. **YP-015** L11:C7 — quote '~' so it loads as the string you see
9. **YP-017** L12:C9 — quote '0x1F' so it loads as the string you see
10. **YP-017** L13:C5 — quote '1_000' so it loads as the string you see
11. **YP-010** L16:C2 — quote 'on' so it loads as the string you see
12. **YP-010** L16:C6 — quote 'yes' so it loads as the string you see
13. **YP-010** L17:C2 — quote 'off' so it loads as the string you see
14. **YP-010** L17:C7 — quote 'NO' so it loads as the string you see

Needs a human decision (not auto-repaired):
- YP-010 L14: trap inside a flow collection; quote it manually inside the flow
- YP-012 L14: trap inside a flow collection; quote it manually inside the flow
- YP-013 L14: trap inside a flow collection; quote it manually inside the flow

# yamlproof repair receipt

- wrote: `examples/fixtures/norway.yaml.proof.yaml` (the original is untouched)
- ops applied: 14/14
- before: CAUTION, risk 100, 17 findings
- after: CAUTION, risk 34, 3 findings

Skipped (needs a human):
- YP-010 L14: trap inside a flow collection; quote it manually inside the flow
- YP-012 L14: trap inside a flow collection; quote it manually inside the flow
- YP-013 L14: trap inside a flow collection; quote it manually inside the flow

Residual findings in the repaired copy:
- YP-010 L14 — 'on' (item)
- YP-012 L14 — '0644' (item)
- YP-013 L14 — '1:30' (item)

