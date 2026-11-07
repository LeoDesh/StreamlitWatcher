from typing import Any

import streamlit as st
from pandas import DataFrame
from streamlit.typing import PlotlyState

from garmin.charts.tools import create_histogram
from garmin.streamlit_helpers.components import (
    get_pagination,
    render_activity_dialog,
    track_visit,
)
from garmin.streamlit_helpers.constants import ACTIVITY_ATTR_COLUMNS
from garmin.streamlit_helpers.load import load_activity_df
from garmin.streamlit_helpers.model import (
    Metric,
    create_metrics_container,
    stream_metrics,
)
from garmin.streamlit_helpers.nagivation import breadcrumbs
from garmin.streamlit_helpers.session_states import (
    ChartEvents,
    get_event_chart_name,
    get_event_state,
    set_event_state,
)
from garmin.utils.misc import filter_mapping, prettify
from garmin.utils.pandas_helpers import (
    aggregate_df_named_column,
    filter_dataframe,
    get_unique_values_per_column,
)
from garmin.utils.time_utils import get_current_month


def clean_up_dict(data: dict[str, Any]) -> dict[str, Any]:
    pace = data["average_pace"]
    data["speed"] = "--" if pace == "--" else data["speed"]


def construct_activity_header(activity: dict[str, Any]) -> str:
    date_str = activity["date"].strftime("%d.%m.%Y")
    activity_type = activity["activity_type"]
    return f"{date_str} -- {activity_type}"


def get_activities(df: DataFrame) -> list[str]:
    return get_unique_values_per_column(df, ["activity_type"])["activity_type"]


def show_latest_activities(
    df: DataFrame, page_size: int = 20, number_of_activities: int = 200
) -> None:
    df = df.head(number_of_activities)
    if df.empty:
        st.info("There are no activities for this selection.")
        return
    latest_activity_records = df.to_dict(orient="records")
    for activity in get_pagination(
        latest_activity_records, page_size, "activity_pagination"
    ):
        clean_up_dict(activity)
        activity_title = construct_activity_header(activity)
        activity = filter_mapping(activity, ACTIVITY_ATTR_COLUMNS)
        create_metrics_container(activity_title, activity)


def get_activity_filter(df: DataFrame) -> dict[str, list[str] | None]:
    activity_options = get_activities(df)
    activity_col, year_col, _ = st.columns([1, 1, 2])
    activity_list = activity_col.multiselect(
        "Activity Type",
        options=activity_options,
        placeholder="Choose an activity",
        default=None,
    )
    activity_year = year_col.multiselect(
        "Activity Year",
        options=df["year"].unique().tolist(),
        placeholder="Choose a year",
        default=None,
    )
    initial_filters = {"activity_type": activity_list, "year": activity_year}
    return {
        filter_col: values for filter_col, values in initial_filters.items() if values
    }


def get_top_activity(df: DataFrame) -> tuple[str, int]:
    agg_df = aggregate_df_named_column(
        df,
        "activity_type",
        "activity_type",
        col_name="Total",
        agg_func="count",
        sort_asc=False,
    ).reset_index(drop=True)
    return agg_df.loc[0, ["activity_type", "Total"]]


def get_activity_count(df: DataFrame) -> int:
    return len(df)


def get_metrics(df: DataFrame, description: str) -> list[Metric]:
    if df.empty:
        return []
    current_activity_count = get_activity_count(df)
    top_activity, count = get_top_activity(df)
    return [
        Metric(label=f"Activities in {description}", value=current_activity_count),
        Metric(
            label=f"Top Activity in {description}",
            value=f"{top_activity}: {count}",
        ),
    ]


def render_activities_metrics(df: DataFrame) -> None:
    current_month = get_current_month()
    current_month_df = filter_dataframe(df, {"monthly_date": current_month})
    current_year_df = filter_dataframe(df, {"year": current_month.year})
    stream_metrics(
        [
            *get_metrics(current_month_df, current_month.strftime("%B, %Y")),
            *get_metrics(current_year_df, str(current_month.year)),
        ]
    )


def validate_streamlit_chart_selection(state: PlotlyState) -> tuple[Any, Any]:
    if not (state and "selection" in state and "points" in state["selection"]):
        return None
    points = state.selection.points
    if not points:
        return (None, None)
    clicked_point = points[0]
    return (clicked_point.get("x"), clicked_point.get("y"))


@track_visit
def main() -> None:
    breadcrumbs(__file__)
    st.header("Overview", text_alignment="center")
    set_event_state(ChartEvents.ACTIVITY_DIALOG)
    df = load_activity_df()
    render_activities_metrics(df)
    with st.container(border=True):
        _, segmented_control_col = st.columns([5, 1])
        state = segmented_control_col.segmented_control(
            label="",
            options=["History", "Histogram"],
            selection_mode="single",
            default="History",
            label_visibility="hidden",
        )
        if state == "History":
            st.header("Activity History")
            filters = get_activity_filter(df)
            activity_df = filter_dataframe(df, filters)
            show_latest_activities(activity_df)
        else:
            st.header("Activity Histogram")
            year = get_current_month().year
            activity_df = filter_dataframe(df, {"year": year})
            agg_df = aggregate_df_named_column(
                activity_df,
                "activity_type",
                "activity_type",
                col_name="units",
                agg_func="count",
                sort_asc=False,
            )
            agg_df.columns = [prettify(col) for col in agg_df.columns]
            fig = create_histogram(
                agg_df,
                f"Exercised Activities in {year}",
                "%{y} %{x} units exercised<extra></extra>",
            )
            event = st.plotly_chart(
                fig,
                width="stretch",
                on_select="rerun",
                key=get_event_chart_name(ChartEvents.ACTIVITY_DIALOG),
                height=450,
            )
            activity, _ = validate_streamlit_chart_selection(event)
            if not activity:
                st.caption("Click on a activity to view the individual units.")
                return
            previously_selected_activity = get_event_state(ChartEvents.ACTIVITY_DIALOG)
            if activity != previously_selected_activity:
                set_event_state(ChartEvents.ACTIVITY_DIALOG)
                df = filter_dataframe(df, {"activity_type": activity})
                render_activity_dialog(activity, df, 5)


if __name__ == "__main__":
    main()
