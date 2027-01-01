import streamlit as st
from pandas import DataFrame

from garmin.streamlit_helpers.components import track_visit
from garmin.streamlit_helpers.load import (
    load_activity_df,
    load_running_df,
    load_steps_df,
)
from garmin.streamlit_helpers.model import Metric, stream_metrics
from garmin.streamlit_helpers.nagivation import get_page_mapping, prettify_section
from garmin.utils.pandas_helpers import aggregrate_df_by_dict, filter_dataframe
from garmin.utils.time_utils import get_current_year


def filter_df_for_current_year(df: DataFrame, column: str = "year") -> DataFrame:
    current_year = get_current_year()
    return filter_dataframe(df, {column: current_year})


def render_metrics(dfs: list[DataFrame]) -> None:
    metric_creation_list = [get_running_metric, get_activity_metric, get_step_metric]
    metrics = [
        metric_func(filter_df_for_current_year(df))
        for metric_func, df in zip(metric_creation_list, dfs)
    ]
    stream_metrics(metrics, num_cols=len(metrics))


def get_aggregate_record(
    df: DataFrame, aggregation_mapping: dict[str, tuple[str, str]]
) -> dict[str, int | float]:
    agg_df = aggregrate_df_by_dict(df, "year", aggregation_mapping)
    return (
        agg_df.to_dict(orient="records")[0]
        if not agg_df.empty
        else dict.fromkeys(aggregation_mapping, 0) | {"year": get_current_year()}
    )


def get_running_metric(df: DataFrame) -> Metric:
    running_record = get_aggregate_record(
        df, {"units": ("year", "count"), "distance": ("distance", "sum")}
    )
    return Metric(
        label=f"Runs in {running_record['year']}",
        value=f"{running_record['distance']} km in {running_record['units']} Units",
    )


def get_activity_metric(df: DataFrame) -> Metric:
    activity_record = get_aggregate_record(df, {"units": ("year", "count")})
    return Metric(
        label=f"Activities in {activity_record['year']}",
        value=f"Total of  {activity_record['units']} activities",
    )


def get_step_metric(df: DataFrame) -> Metric:
    steps_record = get_aggregate_record(
        df, {"steps": ("Steps", "sum"), "distance": ("Distance", "sum")}
    )
    return Metric(
        label=f"Steps in {steps_record['year']}",
        value=f"{steps_record['steps']:,.0f} steps taken",
    )


def render_cards() -> None:
    section_home_page_mapping = {
        section: pages[0] for section, pages in get_page_mapping().items() if section
    }
    pages = section_home_page_mapping.values()
    sections = section_home_page_mapping.keys()
    descriptions = [
        "Check distance, pace and overall running statistics.",
        "View any activity.",
        "Investigate daily steps.",
    ]
    cols = st.columns(len(descriptions))
    for section, page, col, description in zip(
        sections, pages, cols, descriptions, strict=False
    ):
        with col, st.container(border=True):
            st.subheader(prettify_section(section))
            st.write(description)
            st.page_link(page, label=f"Go to {section}")


@track_visit
def main() -> None:
    st.header("Activity Diary")
    running_df, activity_df, steps_df = (
        load_running_df(),
        load_activity_df(),
        load_steps_df(),
    )
    render_metrics([running_df, activity_df, steps_df])
    render_cards()


if __name__ == "__main__":
    main()
