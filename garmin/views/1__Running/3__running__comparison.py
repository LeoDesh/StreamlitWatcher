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
from garmin.utils.pandas_helpers import filter_dataframe
from garmin.utils.time_utils import get_current_year


def render_comparison_metrics(df: DataFrame) -> None:
    current_year = get_current_year()
    df = filter_dataframe(df, {"year": current_year})
    distance, speed, time, hpm = (
        df["distance"].mean(),
        df["speed"].mean(),
        df["time_in_minutes"].mean(),
        df["average_heart_rate"].mean(),
    )
    metrics_dict = {
        "Current Year Average Distance": f"{distance:.02f} km",
        "Current Year Average Pace": transform_speed_to_pace_prettified(speed),
        "Current Year Average Time": transform_seconds_to_hour_minutes_seconds_format(
            time * 60
        ),
        "Current Year Average HPM": f"{hpm:.0f}",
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
    render_comparison_metrics(df)
    render_comparison_dashboard(df)


if __name__ == "__main__":
    main()
