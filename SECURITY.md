# Security Policy

## Report a vulnerability

Open a private security advisory on this repository, or contact the
maintainer through the repository's contact channel. Please do not
open a public issue with exploit details.

## Scope

The engine (`yamlproof.py`), its CLI, and the committed artifacts.
Out of scope: whatever downstream YAML loader finally consumes the
audited file — yamlproof reports and repairs text; it cannot
guarantee the loader's behavior.

## Security posture (summary)

- **Never loads the YAML it audits.** No deserialization, no
  loader, no constructor; the engine is a text auditor. The
  historical `yaml.load` arbitrary-code-execution class of bugs
  (CVE-2017-18342, CVE-2020-1747 in PyYAML) has no analogue here
  because nothing is deserialized.
- **Never modifies the original file.** Audit is read-only;
  repair writes a new path only and refuses the original. Both
  claims are hash/test-proven.
- **Untrusted-data policy.** Instruction-shaped text inside the file
  is flagged as data (YP-020) and never followed; hostile fixtures
  ship in `examples/` and CI proves their text never leaks into
  clean reports.
- **Credential masking.** Values under secret-shaped keys and
  credential-shaped token patterns are masked in every report
  surface; CI greps every committed artifact for credential-shaped
  strings.
- **Fail closed.** Undecodable bytes, NUL, and every budget breach
  (size, lines, line length, depth, nodes) return REFUSE with
  nothing written. Adversarial inputs are test-pinned to terminate.
- **Zero dependencies.** Stdlib only; no eval/exec/subprocess/
  network anywhere in the source (test-pinned), so the supply-chain
  surface is the Python standard library itself.

## Known limitations

Documented in `references/threat-model.md` — flow-context traps are
reported but not auto-repaired; nested flow internals are audited at
the outer level; anchor-amplification is not detected; opaque-legal
shapes reduce measured coverage instead of being guessed.
