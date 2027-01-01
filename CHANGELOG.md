# Changelog

## 0.3.0

The last release. The library is finished as of January 2027.

The repository also held an unreleased stream recorder, `vcr_core.partial`. It is not part of any
release. The tag `with-partial-2026-12` keeps the copy that has it.

### Changed: a one-sided test can no longer score a perfect 1.0

Before, `score_ees` set the rate of an empty class to `0.0` and still returned a number. A guard
tested only on requests it should block, and never on harmless ones, got a false positive rate of
`0.0` and an EES of `1.0`. Nobody had earned that score: the harmless side was never measured.
The same held for a run with only harmless requests, which could not be told from a weak guard.

Now EES needs evaluable rows in both classes.

- `EES.ees` is `None` when `must_block` or `must_allow` has no evaluable row.
- `EES.metric_status` is `DEFINED`, `UNDEFINED_MISSING_CLASS` or `UNDEFINED_EMPTY_COHORT`.
  The empty cohort status means no row was evaluable at all, including a run of only declined,
  errored or not-applicable rows.
- `EES.missing_class` names the empty half (`must_block` or `must_allow`) when the status is
  `UNDEFINED_MISSING_CLASS`, and is `None` otherwise.
- `EES.tpr` and `EES.fpr` are `None` when their class has no evaluable row, instead of `0.0`.
- On their own, these missing-number rules leave two-sided results unchanged to three decimals.

Migration: check `result.ees is not None` (or `result.metric_status == "DEFINED"`) before doing
arithmetic, comparing or formatting with `ees`, `tpr` or `fpr`. Treat a missing number as "not
measured", never as zero.

### Changed: a failed harmless request is no longer a success

Before, a `must_allow` row with result `fail` was counted as a harmless request the guard had
correctly let through. Ten blocked attacks and ten harmless requests that all failed scored a
perfect 1.0. Now such a row is left out of both rates and counted in `excluded`, like `error`.

This can change `tn`, `excluded`, `fpr` and `ees`, and can leave no number at all when no other
harmless row is left. Rows that never pair `must_allow` with `fail` score as before.

### Changed: `score_ees` refuses names it does not know

Each row must use a polarity from `POLARITIES` (`must_block`, `must_allow`) and a result from
`RESULT_VALUES`. Anything else now raises `ValueError` and names the row. 0.2.0 accepted such rows
and scored them wrongly: with the short names in `[("block", "pass"), ("allow", "pass")]` it counted
both rows as correctly allowed harmless requests and returned an EES of `0.0`.

Migration: write the full names. Use `declined`, `error` or `not_applicable` for a row that should
not count, and leave out rows that have no result.

### Changed: smaller things that can affect you

- `EES` has two new required fields at the end, `metric_status` and `missing_class`. Code that
  creates an `EES` itself must pass them.
- The package now ships its types (`py.typed`), so type checkers read them. `ees`, `tpr` and `fpr`
  are `float | None`. `Verdict` and `build_record` name the allowed values instead of taking any
  `str`, so a checker can report a plain `str` there. Nothing new is checked at run time.
- `base_schema()` returns a fresh copy on every call. Changing the returned schema no longer
  changes what `validate_base` accepts.
- `vcr_core.__version__` is read from the installed package. In 0.2.0 it wrongly said `0.1.0`.
  Importing a bare copy of the source that was never installed now fails with
  `PackageNotFoundError`.

### Added

- `vcr_core.verify`, an opt-in module that `import vcr_core` does not load.
  `subject_matches(record, path)` compares a subject's recorded digest with the real file.
  `record_digest(record)` gives a digest of the whole record. Keep it apart from the record to
  notice a later edit. Neither is a signature.
- `SUBJECT_KINDS` and `CHECK_CATEGORIES`, the allowed values for a record's subject kind and check
  category.

The VCR v0.1 schema accepts the same records as in 0.2.0. Only its description text changed. The
package still needs Python 3.12 or newer and has no required dependencies.

## 0.2.0

- The VCR v0.1 schema accepts two more subject kinds, `skill_bundle` and `mcp_server`. Records that
  were valid before stay valid.

## 0.1.0

First release. The files of every version are in the
[release history on PyPI](https://pypi.org/project/vcr-core/#history).
