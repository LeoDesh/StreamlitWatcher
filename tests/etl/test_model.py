import pytest

from garmin.etl.model import DEFAULT_ATTR_COLUMNS, get_activity, get_activity_metrics


@pytest.mark.etl
@pytest.mark.parametrize(
    "activity,expected",
    [
        ("Treadmill", ["distance", "average_pace", *DEFAULT_ATTR_COLUMNS]),
        ("Indoor Cycling", ["distance", "speed", *DEFAULT_ATTR_COLUMNS]),
        ("Swimming", ["distance", "max_heart_rate", *DEFAULT_ATTR_COLUMNS]),
        ("running", DEFAULT_ATTR_COLUMNS),
        ("nothing", DEFAULT_ATTR_COLUMNS),
        ("Unknown", DEFAULT_ATTR_COLUMNS),
    ],
)
def test_get_activity_metrics(activity: str, expected: tuple[str, str]):
    assert get_activity_metrics(activity) == expected


@pytest.mark.etl
@pytest.mark.parametrize(
    "activity,expected",
    [("Running", "Running"), ("indoor_cycling", None), ("running", None)],
)
def test_activity_value(activity: str, expected: str):
    assert get_activity(activity) == expected
