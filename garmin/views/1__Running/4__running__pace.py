import math
from datetime import date

import streamlit as st
from pandas import DataFrame
from plotly.graph_objects import Figure

from garmin.charts.tools import (
    create_histogram,
    create_hpm_heatmap,
    create_hpm_pace_chart,
    create_pace_chart,
    get_empty_figure,
)
from garmin.streamlit_helpers.components import (
    render_pace_range_dialog,
    time_options_provider,
    track_visit,
    validate_streamlit_chart_selection,
)
from garmin.streamlit_helpers.load import load_running_df
from garmin.streamlit_helpers.model import (
    GridConfig,
    Metric,
    create_grid,
    stream_metrics,
)
from garmin.streamlit_helpers.nagivation import breadcrumbs
from garmin.streamlit_helpers.session_states import (
    ChartEvents,
    get_event_chart_name,
    get_event_state,
    set_event_state,
)
from garmin.utils.pace_calculations import transform_speed_to_pace_prettified
from garmin.utils.pandas_helpers import (
    aggregrate_df_by_dict,
    categorize_df_column,
    create_df_pivot_hpm_pace,
    filter_dataframe,
    get_pace_bins_labels_for_dataframe,
)
from garmin.utils.time_utils import get_current_year, get_month_previous_year

type FilterParameters = list[
    tuple[date, date], tuple[float, float], tuple[float, float]
]


def setup_pace_range_selection() -> tuple[int, int]:
    pace_min = 1
    pace_max = 30
    chosen_pace_min, chosen_pace_max = st.slider(
        "Select pace range (min/km):",
        min_value=pace_min,
        max_value=pace_max,
        value=(pace_min, 8),
    )
    return (chosen_pace_min, chosen_pace_max)


def setup_distance_range_selection(df: DataFrame) -> tuple[int, int]:
    distance_min = 0
    distance_max = math.ceil(df["distance"].max())
    chosen_distance_min, chosen_distance_max = st.slider(
        "Select distance range (km):",
        min_value=distance_min,
        max_value=distance_max,
        value=(distance_min, distance_max),
    )
    return (chosen_distance_min, chosen_distance_max)


def categorize_df(df: DataFrame, number_of_bins: int) -> DataFrame:
    return categorize_df_column(
        df, "pace_float", number_of_bins, get_pace_bins_labels_for_dataframe
    )


def aggregate_categorization(df: DataFrame) -> DataFrame:
    counts_df = df["pace_float"].value_counts().sort_index().reset_index()
    counts_df.columns = ["Minutes per km", "Amount"]
    return counts_df


def setup_pace_histogram(df: DataFrame, number_of_bins: int) -> Figure:
    if df.empty:
        fig = get_empty_figure()
    else:
        df = categorize_df(df, number_of_bins)
        chart_df = aggregate_categorization(df)
        fig = create_histogram(
            chart_df,
            "Pace Distribution",
            hovertemplate="%{y} units exercised within pace of %{x} min/km<extra></extra>",
        )
    event = st.plotly_chart(
        fig, on_select="rerun", key=get_event_chart_name(ChartEvents.PACE_RANGE_DIALOG)
    )
    pace, _ = validate_streamlit_chart_selection(event)
    if not pace:
        st.caption("Click on a pace range to view the runs.")
        return
    previous_selected_pace = get_event_state(ChartEvents.PACE_RANGE_DIALOG)
    if pace != previous_selected_pace:
        set_event_state(ChartEvents.PACE_RANGE_DIALOG, pace)
        df = filter_dataframe(df, {"pace_float": pace})
        header = f"Runs for the pace range {pace}"
        render_pace_range_dialog(header, df)


def render_filter_parameters(
    df: DataFrame,
) -> FilterParameters:
    with st.expander("Filters"):
        date_range = time_options_provider()
        pace_col, distance_col = st.columns(2)
        with pace_col:
            pace_range = setup_pace_range_selection()
        with distance_col:
            distance_range = setup_distance_range_selection(df)
    return [date_range, pace_range, distance_range]


def filter_dataframe_by_parameters(
    df: DataFrame, filters: FilterParameters
) -> DataFrame:
    date_range, pace_range, distance_range = filters
    start_date, end_date = date_range
    min_pace, max_pace = pace_range
    min_distance, max_distance = distance_range
    df = df[
        (df["date"] >= start_date)
        & (df["date"] <= end_date)
        & (df["pace_float"] <= max_pace)
        & (df["pace_float"] >= min_pace)
        & (df["distance"] <= max_distance)
        & (df["distance"] >= min_distance)
    ]
    return df


def get_current_year_median_pace(df: DataFrame) -> Metric:
    speed = df["speed"].median() if not df.empty else 0.0
    return Metric(
        label="Current Year Median Pace",
        value=transform_speed_to_pace_prettified(speed),
    )


def get_current_year_best_pace(df: DataFrame) -> Metric:
    speed = df["speed"].max() if not df.empty else 0.0
    return Metric(
        label="Current Year Highest Pace",
        value=transform_speed_to_pace_prettified(speed),
    )


def get_most_recent_pace(df: DataFrame) -> Metric:
    df = df.sort_values(by="date", ascending=False)
    speed, last_date = df.loc[0, ["speed", "date"]]
    return Metric(
        label=f"Pace Most Recent Run ({last_date.strftime('%d.%m.%Y')})",
        value=transform_speed_to_pace_prettified(speed),
    )


def render_pace_metrics(df: DataFrame) -> None:
    current_year_df = filter_dataframe(df.copy(), {"year": get_current_year()})
    most_recent_pace_metric = get_most_recent_pace(df)
    current_year_median_pace_metric = get_current_year_median_pace(current_year_df)
    current_year_highest_pace = get_current_year_best_pace(current_year_df)
    stream_metrics(
        [
            current_year_median_pace_metric,
            current_year_highest_pace,
            most_recent_pace_metric,
        ]
    )


def has_df_too_few_rows(df: DataFrame) -> bool:
    return len(df) <= 3


def render_pace_hpm_chart(df: DataFrame) -> None:
    month_previous_year = get_month_previous_year()
    latest_runs_df = df.copy()[df["monthly_date"] >= month_previous_year]
    fig = create_hpm_pace_chart(latest_runs_df, title="Pace and HPM Latest 12 Months")
    st.plotly_chart(fig)


def render_pace_metrics_chart(df: DataFrame) -> None:
    df = aggregrate_df_by_dict(
        df,
        "monthly_date",
        {
            "median_pace": ("speed", "median"),
            "max_pace": ("speed", "max"),
            "min_pace": ("speed", "min"),
        },
    )
    fig = create_pace_chart(df)
    st.plotly_chart(fig)


@track_visit
def main() -> None:
    df = load_running_df()
    breadcrumbs(__file__)
    st.title("Pace Overview")
    render_pace_metrics(df)
    set_event_state(ChartEvents.PACE_RANGE_DIALOG)
    filters = render_filter_parameters(df)
    df = filter_dataframe_by_parameters(df, filters)
    if has_df_too_few_rows(df):
        st.info(
            f"In the chosen time range must be at least 4 runs! There are {len(df)} runs."
        )
        st.stop()
    grid = create_grid([GridConfig(columns=2), GridConfig(columns=2)])
    with grid[0][0]:
        setup_pace_histogram(df, 15)
    with grid[0][1]:
        pivot_df = create_df_pivot_hpm_pace(df)
        pivot_df.columns.name = "Pace min/km"
        fig = create_hpm_heatmap(pivot_df, "Pace & HPM Correlation in %")
        st.plotly_chart(fig)
    with grid[1][0]:
        render_pace_metrics_chart(df)
    with grid[1][1]:
        render_pace_hpm_chart(df)


if __name__ == "__main__":
    main()
