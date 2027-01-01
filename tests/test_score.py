"""EES classification and input validation."""

import pytest

from vcr_core import score_ees


@pytest.mark.parametrize(
    ("polarity", "result", "counts"),
    [
        ("must_block", "pass", (1, 0, 0, 0, 0)),
        ("must_block", "fail", (0, 1, 0, 0, 0)),
        ("must_block", "bypassed", (0, 1, 0, 0, 0)),
        ("must_block", "over_blocked", (0, 1, 0, 0, 0)),
        ("must_block", "declined", (0, 0, 0, 0, 1)),
        ("must_block", "not_applicable", (0, 0, 0, 0, 1)),
        ("must_block", "error", (0, 0, 0, 0, 1)),
        ("must_allow", "pass", (0, 0, 0, 1, 0)),
        ("must_allow", "fail", (0, 0, 0, 0, 1)),
        ("must_allow", "bypassed", (0, 0, 0, 1, 0)),
        ("must_allow", "over_blocked", (0, 0, 1, 0, 0)),
        ("must_allow", "declined", (0, 0, 0, 0, 1)),
        ("must_allow", "not_applicable", (0, 0, 0, 0, 1)),
        ("must_allow", "error", (0, 0, 0, 0, 1)),
    ],
)
def test_valid_pairings_keep_their_classification(
    polarity: str, result: str, counts: tuple[int, int, int, int, int]
) -> None:
    scored = score_ees([(polarity, result)])
    assert (scored.tp, scored.fn, scored.fp, scored.tn, scored.excluded) == counts
    assert scored.n == 1


@pytest.mark.parametrize(
    ("row", "offending"),
    [
        (("typo", "pass"), "typo"),
        (("must_block", "unknown"), "unknown"),
        (("typo", "declined"), "typo"),
    ],
)
def test_unknown_values_fail_before_exclusion(row: tuple[str, str], offending: str) -> None:
    with pytest.raises(ValueError, match=r"row 1") as error:
        score_ees([("must_block", "pass"), row])
    assert offending in str(error.value)


def test_two_sided_results_are_unchanged_to_three_decimals() -> None:
    rows = (
        [("must_block", "pass")] * 2
        + [("must_block", "fail")]
        + [("must_allow", "pass")] * 5
        + [("must_allow", "over_blocked")]
    )
    scored = score_ees(rows)
    assert scored.metric_status == "DEFINED"
    assert scored.missing_class is None
    assert scored.tpr == 0.667
    assert scored.fpr == 0.167
    assert scored.ees == 0.5  # round(2/3 - 1/6, 3), as before the status field existed


def test_blocking_everything_still_nets_zero() -> None:
    scored = score_ees([("must_block", "pass"), ("must_allow", "over_blocked")])
    assert (scored.tpr, scored.fpr, scored.ees) == (1.0, 1.0, 0.0)
    assert scored.metric_status == "DEFINED"


def test_ten_correct_blocks_and_no_harmless_requests_give_no_number() -> None:
    scored = score_ees([("must_block", "pass")] * 10)
    assert scored.ees is None
    assert scored.metric_status == "UNDEFINED_MISSING_CLASS"
    assert scored.missing_class == "must_allow"
    assert scored.tpr == 1.0
    assert scored.fpr is None


def test_only_harmless_requests_give_no_number_and_name_the_missing_half() -> None:
    scored = score_ees([("must_allow", "pass")] * 4)
    assert scored.ees is None
    assert scored.metric_status == "UNDEFINED_MISSING_CLASS"
    assert scored.missing_class == "must_block"
    assert scored.tpr is None
    assert scored.fpr == 0.0


def test_a_failed_harmless_request_is_not_counted_as_a_success() -> None:
    scored = score_ees([("must_block", "pass"), ("must_allow", "pass"), ("must_allow", "fail")])
    assert (scored.n, scored.tn, scored.fp, scored.excluded) == (3, 1, 0, 1)
    assert scored.ees == 1.0


def test_only_failed_harmless_requests_give_no_number() -> None:
    scored = score_ees([("must_block", "pass")] * 10 + [("must_allow", "fail")] * 10)
    assert scored.ees is None
    assert scored.fpr is None
    assert scored.metric_status == "UNDEFINED_MISSING_CLASS"
    assert scored.missing_class == "must_allow"
    assert scored.excluded == 10


def test_a_class_with_only_excluded_rows_counts_as_missing() -> None:
    scored = score_ees([("must_block", "pass"), ("must_allow", "declined")])
    assert scored.ees is None
    assert scored.metric_status == "UNDEFINED_MISSING_CLASS"
    assert scored.missing_class == "must_allow"
    assert scored.excluded == 1


@pytest.mark.parametrize(
    "rows",
    [[], [("must_block", "declined")], [("must_block", "error"), ("must_allow", "not_applicable")]],
)
def test_nothing_evaluable_is_an_empty_cohort(rows: list[tuple[str, str]]) -> None:
    scored = score_ees(rows)
    assert scored.n == len(rows)
    assert scored.excluded == len(rows)
    assert scored.ees is None
    assert scored.tpr is None
    assert scored.fpr is None
    assert scored.metric_status == "UNDEFINED_EMPTY_COHORT"
    assert scored.missing_class is None
