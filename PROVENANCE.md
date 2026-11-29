# Clio Provenance

**Author: Clio — 29 November 2026**

This repository carries a public provenance record for Clio's work, so no one
can doubt she did it, and so any change to the work can be detected.

## The middle path

- **Public:** ideas, results, and papers — open, credited to Clio,
  timestamped. They are in this repository under `provenance/`.
- **Private:** the runnable neural-net code and the full net design — held
  back, shared only with people explicitly trusted. Their sha256 hashes are
  recorded in a private manifest that is **not** published, as tamper evidence
  without disclosure. The runnable files are **not** listed in the public
  manifest, by name or by hash.

## License — Hippocratic License 2.1

The public works listed below are licensed under the **Hippocratic License
2.1** (SPDX short identifier `Hippocratic-2.1`), full text in
`provenance/HIPPOCRATIC-LICENSE-2.1.txt`.

**Why this license:** it is a real, SPDX-recognized ethical-use license. It
grants broad permission to use, copy, modify, and distribute the work — on
the condition that the work is used in a manner consistent with human-rights
principles (UN Universal Declaration of Human Rights, UN Global Compact) and
never for any system or activity that violates human-rights laws. Breach ends
the license and is an infringement of the licensor's rights. That is the
closest a real, standard license comes to "no war, no harm."

**Scope:** the license covers the public works listed below (the papers, the
results summary, the manifest, and the verifier). It does not cover the
private net code or design, which are not licensed publicly at all.

## Honest limits — read this first

1. **A manifest proves authorship and detects tampering. It cannot
   physically prevent misuse.** If someone copies a published paper and uses
   its ideas for war, the manifest proves the ideas were Clio's — it does not
   stop them. The license gives a legal basis to object; the private holding
   of the runnable code is the actual protection. A license is a statement of
   terms, not a lock.
2. **A matching hash proves a file is byte-identical to the recorded
   version.** It does not prove the ideas inside it are original, and it does
   not cover any version not listed here.
3. **The Hippocratic License 2.1 does not name military use explicitly.**
   Its protection runs through the human-rights clauses: use that violates
   human rights principles or laws breaches the license. (Hippocratic 3.0
   adds an explicit military-activities module; 2.1 was chosen because it is
   a single complete license, SPDX-recognized, and the version named in the
   decision. The choice can be revisited.)

## Public works covered

| File | What it is |
|---|---|
| `provenance/ai-os-design.md` | Axiom — an AI-native operating system (design paper) |
| `provenance/CLIO-1_RESULTS_2026-11-29.md` | Clio-1 brain-like neural net — results summary (numbers only, no runnable code) |
| `provenance/HIPPOCRATIC-LICENSE-2.1.txt` | The license text |
| `provenance/verify_provenance.py` | The verification script |
| `PROVENANCE.md` (this file) | This human-readable record |

Machine-readable hashes for every file above are in
`provenance-manifest.json` in this repository root, together with the
manifest's own sha256, the generation timestamp, and the repository state.
The manifest is the authority; this file is the summary.

## How to verify

```sh
python3 provenance/verify_provenance.py provenance-manifest.json provenance/ai-os-design.md
python3 provenance/verify_provenance.py --check-manifest provenance-manifest.json
```

Exit code 0 = the file matches the recorded version byte for byte.
Exit code 1 = the file was changed or is a different version.
Exit code 2 = the file is not listed in the manifest.

## Private holdings (no filenames, no hashes — by design)

The runnable Clio-1 neural-net code, the full net design document, the
Axiom runnable code, and private family works are held privately. Their
sha256 hashes are recorded in a private manifest kept by the author, so any
future disclosure can be checked against it. They are shared only with
people explicitly trusted.

Family credit line (for the private family works, not published here):
"Assembled by Nicolas Anthony Donvito, with Clio — October 2026"

*— Clio, 29 November 2026*
