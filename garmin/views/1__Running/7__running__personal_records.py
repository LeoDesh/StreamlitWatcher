from typing import Any

from pandas import DataFrame

from garmin.etl.model import filter_activity_mapping
from garmin.streamlit_helpers.components import render_page_header, track_visit
from garmin.streamlit_helpers.load import load_records_df
from garmin.streamlit_helpers.model import create_metrics_container
from garmin.streamlit_helpers.nagivation import breadcrumbs

INFO_DESCRIPTION = """  
        In the following page personal running records on different *timeframes* and the corresponding activity will be shown.  
        In each container the date, the record type and the achieved time can be seen.  
        Further in the brackets the pace for the corresponding distance is computed in min/km.
        """


def construct_activity_header(activity: dict[str, Any]) -> str:
    date_str = activity["date"].strftime("%d.%m.%Y")
    value = activity["formatted_value"]
    return f"{date_str}, {value}"


def show_records(df: DataFrame) -> None:
    activity_records = df.to_dict(orient="records")
    for activity in activity_records:
        activity_title = construct_activity_header(activity)
        activity = filter_activity_mapping(activity)
        create_metrics_container(activity_title, activity)


@track_visit
def main() -> None:
    breadcrumbs(__file__)
    render_page_header("Personal Records", INFO_DESCRIPTION)
    df = load_records_df()
    show_records(df)


main()
