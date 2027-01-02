from enum import StrEnum, auto
from pathlib import Path

from garmin.etl.model import Activity

DATA_PATH = Path("garmin/etl/data/")
EXAMPLE_PATH = Path("garmin/etl/example/")
ACTIVITY_FILE_PATH = DATA_PATH / "Activities.csv"
RECORDS_DATA_FILE = DATA_PATH / "PersonalRecords.csv"
STEPS_DATA_FILE = DATA_PATH / "Steps.csv"

MIN_YEAR = 2022
MIN_DISTANCE = 2.5


ACTIVITY_TYPE_MAPPING = {
    "Laufen": Activity.RUNNING,
    "Cardio": Activity.CARDIO,
    "Skifahren": Activity.SKIING,
    "Badminton": Activity.BADMINTON,
    "Tennis": Activity.TENNIS,
    "Gehen": Activity.WALKING,
    "Laufbandtraining": Activity.TREADMILL,
    "Radfahren": Activity.CYCLING,
    "Indoor Cycling": Activity.INDOOR_CYCLING,
    "Schwimmen": Activity.SWIMMING,
    "Sontige": Activity.CARDIO,
}

ACTIVITY_TRANSLATION_MAPPING = {
    "FB": Activity.FOOTBALL,
    "Padel": Activity.PADEL,
    "Schwimmen": Activity.SWIMMING,
    "Tennis": Activity.TENNIS,
    "Indoor Cycling": Activity.INDOOR_CYCLING,
    "Badminton": Activity.BADMINTON,
    "Wandern": Activity.HIKING,
}


class ActivityAttribute(StrEnum):
    ID = auto()
    ACTIVITY_TYPE = auto()
    DATE = auto()
    TITLE = auto()
    DISTANCE = auto()
    CALORIES = auto()
    TIME = auto()
    AVERAGE_HEART_RATE = auto()
    MAX_HEART_RATE = auto()
    AVERAGE_PACE = auto()
    MAX_PACE = auto()
    STEPS = auto()


GARMIN_COLUMNS = {
    "ID": ActivityAttribute.ID,
    "Aktivitätstyp": ActivityAttribute.ACTIVITY_TYPE,
    "Datum": ActivityAttribute.DATE,
    "Titel": ActivityAttribute.TITLE,
    "Distanz": ActivityAttribute.DISTANCE,
    "Kalorien": ActivityAttribute.CALORIES,
    "Gesamtzeit": ActivityAttribute.TIME,
    "Ø Herzfrequenz": ActivityAttribute.AVERAGE_HEART_RATE,
    "Maximale Herzfrequenz": ActivityAttribute.MAX_HEART_RATE,
    "Ø Geschwindigkeit": ActivityAttribute.AVERAGE_PACE,
    "Maximale Geschwindigkeit": ActivityAttribute.MAX_PACE,
    "Schritte": ActivityAttribute.STEPS,
}
