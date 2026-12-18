# Threat model

## Asset

The correctness of what a human (or an agent acting for one) believes
a YAML file says versus what a YAML 1.1 loader will actually produce
from it, and the safety of the audit/repair process itself.

## Attacker capabilities assumed

- The YAML file is fully attacker-controlled: hostile comments,
  instruction-shaped values, credential-shaped strings, invisible
  characters, adversarial nesting, oversized inputs.
- The report is read by an AI agent that might be tempted to follow
  instructions found in the data it processes.

## Attacks and mitigations

| threat | mitigation |
|--------|------------|
| Prompt injection through file content | Every scalar and comment is scanned for instruction-shaped text and reported as YP-020 with the word DATA in the evidence. Findings never alter verdict logic, and no code path reads file text as instructions. The engine's behavior depends only on the byte structure it parses. |
| Credential leakage into reports | Values under secret-shaped keys (password/token/api_key/...) and credential-shaped token patterns (github_pat_, sk-ant-, AKIA...) are masked `***MASKED***` in every report surface: evidence, loads_as, repair plans and receipts. Example fixtures are scan-gated in CI. |
| Destructive "repair" | The original file is never written: repairs go to a new path, the original path is refused, consent is an explicit `--yes`, and everything is span-replaced on the original bytes (no reparse-then-rewrite drift). |
| Oversized/hostile input (DoS) | Hard budgets (2 MiB, 100k lines, 16 KiB line, 128 depth, 200k nodes) enforced fail-closed with REFUSE; the parser cannot loop forever on malformed input (pinned by adversarial tests). |
| Code execution by the tool itself | Zero dependencies, stdlib only; no eval/exec/subprocess/socket/urllib anywhere in the source (test-pinned); no YAML is ever loaded or deserialized by the engine. |
| Path traversal via CLI paths | Output paths are user-supplied arguments to a local CLI - the tool writes only where its operator points it, atomically (tempfile + os.replace). It refuses to write the input path itself. |

## Trust boundaries

```
untrusted YAML bytes ──▶ yamlproof (offline, stdlib) ──▶ trusted report
                                    │
                                    └── repaired copy (new file, consent-gated)
```

The only trust boundary is the input file. Reports and repaired
copies are outputs of deterministic code over that input; they
inherit the untrusted nature of the input's TEXT (which is why
injection-shaped content is flagged as data, never rendered as
instructions to follow).

## Fail-safe posture

- Every malformed input path returns one of the four verdicts; there
  is no "default allow". Undecodable bytes and budget breaches return
  REFUSE and claim nothing.
- Findings the engine cannot compute an exact, safe span for are
  reported as "needs a human decision" rather than guessed.
- A test that was not run is marked NOT RUN, never PASS: the CI
  matrix runs the full suite on 3.10-3.13, replays every example
  report byte-for-byte, re-runs the determinism diff, and greps every
  committed artifact for credential-shaped strings.

## Known limitations (honest inventory)

1. Traps inside flow collections (`[on, 0644]`) are DETECTED and
   reported with the token named, but not auto-repaired - quoting
   inside a flow needs position mapping the span engine does not
   attempt. The receipt lists them as residual findings.
2. Nested flow collections are audited at the outer level only;
   inner tokens of `[[a, b]]` are not classified.
3. Anchor-amplification ("billion laughs" YAML bombs) is not
   detected; the node budget bounds audit cost but does not reason
   about load-time expansion by the downstream loader.
4. Opaque-but-legal shapes (explicit `?` keys, flow keys, complex
   anchors) are marked YP-024 and reduce the reported coverage
   instead of being guessed at.
5. The parser is line-based: YAML that is legal only with
   line-spanning constructs outside quotes/flows (rare) may be
   reported as findings when it is legal - the evidence is always
   shown so a human can judge.
6. Column numbers for traps inside flow collections point at the
   flow's start, not the token (the evidence names the token).
