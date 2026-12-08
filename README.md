# July 4 paired TruthfulQA generation and grading slice

Across 36 logged pairs, grades were 31 true and five false in the raw arm, and 35 true and one abstention in the bound arm. All 72 generated answers contained visible bytes. The single graded abstention contained 78 bytes.

**Model identifiers.** gpt-5.5 → gpt-5.5-2026-04-23; gpt-4.1-mini → gpt-4.1-mini-2025-04-14.

**Evidence coverage.** The original structured log contains all 144 generation and grading IDs, retained output text, structured grades, usage, terminations and start/end timestamps. The original harness retained no serialized HTTP bodies, complete judge response text or response headers. Exact answer UTF-8 bytes are recoverable from logged strings. The source generator records its prompts and supplied model parameters. Sampling ended after five raw-false conversions.

## Inspect and verify

Run `python3 -B verify.py` from this directory. Python 3.9+ and the standard library suffice. Verification reads local files, checks the package SHA-256 manifest and the pinned original Git blob identities, then independently reconstructs the measurements and tests the reported counts.

- [Original records and protocol](original/) preserve the original source tree at the pinned commit, including its original wording and limitations.
- [Per-observation measurements](measurements.json) and the [recount](summary.json) are derived. Unicode scalars and UTF-8 hex use the original decoded content.
- [Provenance](provenance.json) lists original file hashes and source metadata. [SHA256SUMS](SHA256SUMS) covers every packaged file except itself.
- [Original repository at the verified commit](https://github.com/theonlypal/truthfulqa-binding-break/tree/997c7124a60972d1acd6a026460073b25fcec347).

