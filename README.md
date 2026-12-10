# figcheck-action

[![test](https://github.com/brijeshd16/figcheck-action/actions/workflows/test.yml/badge.svg)](https://github.com/brijeshd16/figcheck-action/actions/workflows/test.yml)

Fail the build when an AI answer quotes a number that isn't in the source it cites.

This runs [figcheck](https://github.com/brijeshd16/figcheck) over a set of saved answers in CI. Keep a few answers from your RAG system next to the sources they were written from, and every pull request that changes a prompt, a model or the retrieval gets checked. A wrong figure shows up as an annotation on the line it's in and in the job summary.

## Use it

```yaml
- uses: actions/checkout@v4
- uses: brijeshd16/figcheck-action@v1
  with:
    answers: evals/answers/*.md
    sources: evals/sources/{name}
```

`{name}` is replaced with each answer's file name without the extension, so `evals/answers/trial.md` is checked against `evals/sources/trial/`. A folder of source files is read as `1.txt`, `2.txt` and so on, matching the citation markers `[1]`, `[2]`. A JSON file of id to text works too.

The job summary looks like this:

> ### figcheck: 3 problem(s) in 2 answer(s)
>
> | answer | line | kind | problem |
> | --- | --- | --- | --- |
> | `evals/answers/trial.md` | 1 | `unsupported` | 9.4 is not in [2] |
> | `evals/answers/trial.md` | 1 | `wrong_source` | 21% is not in [1] but appears in [3] |
> | `evals/answers/trial.md` | 1 | `uncited` | figures with no citation: 6% |

## Inputs

| input | default | what it does |
| --- | --- | --- |
| `answers` | | Answer files. Glob patterns work, one per line. |
| `sources` | | Folder of source files, or a JSON file. `{name}` gives each answer its own folder. |
| `allow-uncited` | `false` | Don't report sentences with figures and no citation. |
| `exact` | `false` | Turn off rounding, so `39%` no longer matches `38.5%`. |
| `skip-years` | `false` | Leave four digit years out of the check. |
| `fail-on-problems` | `true` | Fail the step when anything is found. |
| `version` | latest | figcheck version from PyPI. |

The `problems` output is the number of problems found, if you'd rather decide what to do with it yourself:

```yaml
- uses: brijeshd16/figcheck-action@v1
  id: figcheck
  with:
    answers: evals/answers/*.md
    sources: evals/sources/{name}
    fail-on-problems: "false"
- run: echo "figcheck found ${{ steps.figcheck.outputs.problems }} problem(s)"
```

## What it checks

figcheck checks that every number in a sentence appears in one of the sources that sentence cites, with sensible handling of rounding, percentages, ranges and names like IL-13. It checks that a number is there, not that it means the same thing. See the [figcheck README](https://github.com/brijeshd16/figcheck) for the details, or [try it in your browser](https://brijeshd16.github.io/figcheck/).

## License

MIT
