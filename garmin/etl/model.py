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
    UNKNOWN = auto()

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

    def get_activity_metrics(self) -> list[str]:
        return [*self.get_individual_activity_metrics(), *DEFAULT_ATTR_COLUMNS]

    def get_individual_activity_metrics(self) -> list[str]:
        for activity_types, attributes in ACTIVITY_ATTR_COLUMN_MAPPING.items():
            if self in activity_types:
                return attributes
        return []


ACTIVITY_ATTR_COLUMN_MAPPING = {
    (Activity.RUNNING, Activity.TREADMILL): ["distance", "average_pace"],
    (
        Activity.CARDIO,
        Activity.TENNIS,
        Activity.BADMINTON,
        Activity.PADEL,
        Activity.HIKING,
        Activity.WALKING,
    ): ["steps", "max_heart_rate"],
    (Activity.SKIING, Activity.SWIMMING, Activity.FOOTBALL): [
        "distance",
        "max_heart_rate",
    ],
    (Activity.CYCLING, Activity.INDOOR_CYCLING): ["distance", "speed"],
}

ACTIVITY_COLORS: dict[Activity, str] = {
    Activity.BADMINTON: "#14B8A6",
    Activity.TENNIS: "#0F684C",
    Activity.PADEL: "#4DF50B",
    Activity.FOOTBALL: "#16A34A",
    Activity.RUNNING: "#FF0000",
    Activity.TREADMILL: "#BD0F2C",
    Activity.CARDIO: "#C26315",
    Activity.CYCLING: "#F50EA8",
    Activity.INDOOR_CYCLING: "#41073E",
    Activity.SKIING: "#06B6D4",
    Activity.SWIMMING: "#0925C7",
    Activity.WALKING: "#B2E205",
    Activity.HIKING: "#776F01",
}


def get_activity(activity: str) -> Activity | None:
    return Activity.get_activity(activity)


def is_activity(activity: str) -> bool:
    return Activity.is_activity(activity)


def get_activity_metrics(activity: str) -> list[str]:
    activity = get_activity(activity)
    return (
        activity.get_activity_metrics()
        if not activity is None
        else DEFAULT_ATTR_COLUMNS
    )


def filter_activity_mapping(activity_record: dict[str, Any]) -> dict[str, Any]:
    activity = activity_record["activity_type"]
    activity_metric_columns = get_activity_metrics(activity)
    return filter_mapping(activity_record, activity_metric_columns)
