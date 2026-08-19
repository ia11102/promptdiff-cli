# promptdiff-cli

A small, standard-library utility for reviewing prompt revisions as semantic line diffs. It normalizes whitespace and case for alignment, then reports removed constraint lines separately so prompt edits can be audited before an evaluation run.

## Quick start

```sh
python -m promptdiff.cli v1.md v2.md
```

Given `v1.md`:

```text
You must answer in English.
Keep responses under 120 words.
Use a neutral tone.
Do not mention pricing.
```

and `v2.md`:

```text
You must answer in English.
Keep responses under 90 words.
Use a neutral tone.
Mention pricing only when asked.
```

the command prints:

```text
  You must answer in English.
~ Keep responses under 120 words.
~ Keep responses under 90 words.
  Use a neutral tone.
~ Do not mention pricing.
~ Mention pricing only when asked.

Removed constraints:
- Do not mention pricing.
```

## How it works

`promptdiff` reads both files as UTF-8 text and compares normalized lines with `difflib.SequenceMatcher`. Normalization collapses repeated whitespace and lowercases text for alignment only; the rendered diff keeps the original wording.

Constraint detection is deliberately lexical. A line is treated as a constraint when it contains markers such as `must`, `should`, `never`, `only`, `do not`, `avoid`, `ensure`, `at most`, or `at least`. The report lists old constraint lines whose normalized text does not appear in the new revision.

## Options

| Option | Effect |
| --- | --- |
| `--json` | Emit the diff and removed constraints as JSON. |
| `--fail-on-removed-constraints` | Exit with status 2 when constraints disappear. |
| `--version` | Print the package version and exit. |

Exit codes: `0` for a completed comparison, `1` for an unreadable input, and `2` when the removal guard is requested and triggered.

## Output format

Line prefixes are stable: `  ` unchanged, `~` changed, `-` removed, and `+` added. JSON output contains `entries`, `counts`, and `removed_constraints` keys, which makes the tool easy to call from evaluation scripts.

## Project layout

```text
promptdiff/       comparison core and CLI
tests/            unittest coverage for diffing and exit codes
pyproject.toml    package metadata and console entry point
```

## Development and tests

The project uses only the Python standard library. Run the suite from the repository root:

```sh
python -m unittest discover -s tests
```

For a quick syntax check:

```sh
python -m py_compile promptdiff/*.py tests/*.py
```

## Limitations and license

The comparison is line-oriented rather than embedding-based; paraphrased constraints can be missed unless they retain recognizable wording. Removed-constraint detection is a review aid, not a policy engine. Released under the MIT license.
