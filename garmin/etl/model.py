from typing import Any

from garmin.utils.misc import filter_mapping

DEFAULT_ATTR_COLUMNS = ["average_heart_rate", "calories", "time"]
ACTIVITY_ATTR_COLUMN_MAPPING = {
    ("Running", "Treadmill"): ["distance", "average_pace"],
    ("Cardio", "Tennis", "Badminton", "Padel Tennis"): ["steps", "max_heart_rate"],
    ("Skiing", "Swimming", "Football"): ["distance", "max_heart_rate"],
    ("Cycling", "Indoor Cycling"): ["distance", "speed"],
}


def get_activity_metrics(activity: str) -> list[str]:
    category = get_activity_category(activity)
    specified_metric_columns = ACTIVITY_ATTR_COLUMN_MAPPING.get(category, [])
    return [*specified_metric_columns, *DEFAULT_ATTR_COLUMNS]


def get_activity_category(activity: str) -> tuple[str]:
    for category in ACTIVITY_ATTR_COLUMN_MAPPING:
        if activity in category:
            return category
    return ()


def filter_activity_mapping(activity_record: dict[str, Any]) -> dict[str, Any]:
    activity = activity_record["activity_type"]
    activity_metric_columns = get_activity_metrics(activity)
    return filter_mapping(activity_record, activity_metric_columns)
