from enum import StrEnum, auto
from typing import Any, Self

from garmin.utils.misc import filter_mapping, prettify

DEFAULT_ATTR_COLUMNS = ["average_heart_rate", "calories", "time"]


class Activity(StrEnum):
    @staticmethod
    def _generate_next_value_(
        name: str, start: int, count: int, last_values: list
    ) -> str:
        return prettify(name)

    BADMINTON = auto()
    CARDIO = auto()
    CYCLING = auto()
    FOOTBALL = auto()
    HIKING = auto()
    INDOOR_CYCLING = auto()
    PADEL = auto()
    RUNNING = auto()
    SKIING = auto()
    SWIMMING = auto()
    TENNIS = auto()
    TREADMILL = auto()
    WALKING = auto()

    @classmethod
    def _missing_(cls, value: Any) -> Self | None:
        return cls.get_activity(value)

    @classmethod
    def get_activity(cls, value: Any) -> Self | None:
        if not cls.is_activity(value):
            return None
        for member in cls:
            if member.value == value:
                return member

    @classmethod
    def is_activity(cls, value: Any) -> bool:
        if isinstance(value, str):
            for member in cls:
                if member.value == value:
                    return True
        return False

    @property
    def prettify(self) -> str:
        return prettify(self.value)

    def get_activity_metrics(self) -> list[str]:
        return [*self.get_individual_activity_metrics(), *DEFAULT_ATTR_COLUMNS]

    def get_individual_activity_metrics(self) -> list[str]: ...


ACTIVITY_ATTR_COLUMN_MAPPING = {
    ("Running", "Treadmill"): ["distance", "average_pace"],
    ("Cardio", "Tennis", "Badminton", "Padel", "Hiking"): ["steps", "max_heart_rate"],
    ("Skiing", "Swimming", "Football"): ["distance", "max_heart_rate"],
    ("Cycling", "Indoor Cycling"): ["distance", "speed"],
}

ACTIVITY_COLORS: dict[Activity, str] = {
    Activity.BADMINTON: "#14B8A6",
    Activity.CARDIO: "#BE3D3D",
    Activity.CYCLING: "#2563EB",
    Activity.FOOTBALL: "#16A34A",
    Activity.HIKING: "#404D48",
    Activity.INDOOR_CYCLING: "#4F46E5",
    Activity.PADEL: "#F59E0B",
    Activity.RUNNING: "#F97316",
    Activity.SKIING: "#06B6D4",
    Activity.SWIMMING: "#0284C7",
    Activity.TENNIS: "#045038",
    Activity.TREADMILL: "#FA042D",
    Activity.WALKING: "#8B5CF6",
}


def get_color(activity: str) -> str:
    activity = get_activity(activity)
    return ACTIVITY_COLORS.get(activity, "#1F0C4D")


def get_activity(activity: str) -> Activity:
    return Activity.get_activity(activity)


def is_activity(activity: str) -> bool:
    return Activity.is_activity(activity)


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
