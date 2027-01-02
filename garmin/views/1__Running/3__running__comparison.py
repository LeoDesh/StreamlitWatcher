import streamlit as st
from pandas import DataFrame

from garmin.charts.tools import create_box_plot_chart
from garmin.streamlit_helpers.components import track_visit
from garmin.streamlit_helpers.load import load_running_df
from garmin.streamlit_helpers.model import Metric, stream_metrics
from garmin.streamlit_helpers.nagivation import breadcrumbs
from garmin.utils.misc import prettify
from garmin.utils.pace_calculations import (
    transform_seconds_to_hour_minutes_seconds_format,
    transform_speed_to_pace_prettified,
)
from garmin.utils.pandas_helpers import aggregrate_df_by_dict, filter_dataframe

MINIMUM_RUNS = 5


def filter_df_by_running_requirement(df: DataFrame) -> DataFrame:
    agg_df = aggregrate_df_by_dict(df, "year", {"total": ("distance", "count")})
    years = agg_df[agg_df["total"] >= MINIMUM_RUNS]["year"].tolist()
    return filter_dataframe(df, {"year": years})


def render_comparison_metrics(df: DataFrame) -> None:
    selected_year = df["year"].max()
    df = filter_dataframe(df, {"year": selected_year})
    distance, speed, time, hpm = (
        df["distance"].mean(),
        df["speed"].mean(),
        df["time_in_minutes"].mean(),
        df["average_heart_rate"].mean(),
    )
    year_description = f"in {selected_year}"
    metrics_dict = {
        f"Average Distance {year_description}": f"{distance:.02f} km",
        f"Average Pace {year_description}": transform_speed_to_pace_prettified(speed),
        f"Average Time {year_description}": transform_seconds_to_hour_minutes_seconds_format(
            time * 60
        ),
        f"Average HPM {year_description}": f"{hpm:.0f}",
    }
    metrics = [
        Metric(label=label, value=value) for label, value in metrics_dict.items()
    ]
    stream_metrics(metrics)


def render_comparison_dashboard(df: DataFrame) -> None:
    select_box_col, _ = st.columns([1, 3])
    category = select_box_col.selectbox(
        "Category",
        options=["distance", "time_in_minutes", "speed", "average_heart_rate"],
        index=0,
        format_func=prettify,
    )
    fig = create_box_plot_chart(df, category)
    st.plotly_chart(fig, width="stretch")


@track_visit
def main() -> None:
    breadcrumbs(__file__)
    st.header("Comparison")
    df = load_running_df()
    df = filter_df_by_running_requirement(df)
    render_comparison_metrics(df)
    render_comparison_dashboard(df)


if __name__ == "__main__":
    main()
