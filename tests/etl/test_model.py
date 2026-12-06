import pytest

from garmin.etl.model import (
    DEFAULT_ATTR_COLUMNS,
    get_activity_category,
    get_activity_metrics,
)


@pytest.mark.etl
@pytest.mark.parametrize(
    "activity,expected",
    [
        ("Running", ("Running", "Treadmill")),
        ("Cycling", ("Cycling", "Indoor Cycling")),
        ("running", ()),
        ("nothing", ()),
    ],
)
def test_get_activity_category(activity: str, expected: tuple[str, str]):
    assert get_activity_category(activity) == expected


@pytest.mark.etl
@pytest.mark.parametrize(
    "activity,expected",
    [
        ("Treadmill", ["distance", "average_pace", *DEFAULT_ATTR_COLUMNS]),
        ("Indoor Cycling", ["distance", "speed", *DEFAULT_ATTR_COLUMNS]),
        ("Swimming", ["distance", "max_heart_rate", *DEFAULT_ATTR_COLUMNS]),
        ("running", DEFAULT_ATTR_COLUMNS),
        ("nothing", DEFAULT_ATTR_COLUMNS),
    ],
)
def test_get_activity_metrics(activity: str, expected: tuple[str, str]):
    assert get_activity_metrics(activity) == expected
