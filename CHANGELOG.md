# Changelog

## 0.3.0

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
- Two-sided results are unchanged to three decimals.

Migration: check `result.ees is not None` (or `result.metric_status == "DEFINED"`) before doing
arithmetic, comparing or formatting with `ees`, `tpr` or `fpr`. Treat a missing number as "not
measured", never as zero.

## 0.2.0

Earlier releases are listed on the GitHub releases page.
