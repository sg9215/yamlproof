# Contributing

Bug reports, fixture ideas (real-world YAML traps), and fixes are
welcome. The bar for merging is that the safety contracts must stay
true:

1. **The original is never written.** Audit stays read-only; repair
   writes only a new path and refuses the original.
2. **Consent is explicit.** Nothing that changes what a file loads
   to happens without `--yes`; exit codes 0/1/2/3/4 stay a stable
   contract.
3. **Fail closed.** New input shapes must either audit or REFUSE —
   never silently pass.
4. **Deterministic.** No timestamps, randomness, locale dependence,
   or absolute paths in any report; committed example reports must
   byte-replay.
5. **Masking holds.** Any new report surface must mask
   credential-shaped values; CI greps all committed artifacts.
6. **No new dependencies.** Stdlib only, no eval/exec, no subprocess,
   no network.

Process: fork, feature branch, tests for every behavior change
(both directions for any new finding code; a regression test for
every fixed bug), run the full suite on 3.10-3.13, and make sure
`bash examples/make-examples.sh` leaves the committed reports
byte-identical. PRs that weaken a contract to make a test pass will
be declined.
