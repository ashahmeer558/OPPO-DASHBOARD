import streamlit as st
import pandas as pd
import time
from pathlib import Path


st.set_page_config(
    page_title="OPPO Sales Dashboard",
    page_icon=":material/smartphone:",
    layout="wide",
)

DATA_FILE = "OPPO.xlsx"
IMAGE_DIR = Path(__file__).parent / "oppo pic model"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_excel(DATA_FILE)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["MonthLabel"] = df["Date"].dt.strftime("%b")
    df = df.drop(columns=["index"], errors="ignore")
    return df


df = load_data()

st.title("OPPO sales dashboard", icon=":material/smartphone:")
st.caption("Sales performance from January to November 2026")

models = sorted(df["Model"].dropna().unique())
showcase_duration = 60
st.session_state.setdefault("showcase_started_at", time.monotonic())
model_images = {
    "Oppo A18": "WhatsApp Image 2026-12-05 at 3.57.36 PM (2).jpeg",
    "Oppo A3": "WhatsApp Image 2026-12-05 at 3.57.36 PM (1).jpeg",
    "Oppo A38": "WhatsApp Image 2026-12-05 at 3.57.38 PM (1).jpeg",
    "Oppo A3x": "WhatsApp Image 2026-12-05 at 3.57.38 PM (2).jpeg",
    "Oppo A5": "WhatsApp Image 2026-12-05 at 3.57.41 PM (1).jpeg",
    "Oppo A5 Pro": "WhatsApp Image 2026-12-05 at 3.57.41 PM.jpeg",
    "Oppo A58": "WhatsApp Image 2026-12-05 at 3.57.36 PM.jpeg",
    "Oppo A60": "WhatsApp Image 2026-12-05 at 3.57.37 PM.jpeg",
    "Oppo A78": "WhatsApp Image 2026-12-05 at 3.57.37 PM (1).jpeg",
    "Oppo A79": "WhatsApp Image 2026-12-05 at 3.57.37 PM (2).jpeg",
    "Oppo F25 Pro": "WhatsApp Image 2026-12-05 at 3.57.40 PM (1).jpeg",
    "Oppo F27": "WhatsApp Image 2026-12-05 at 3.57.35 PM.jpeg",
    "Oppo F27 Pro": "WhatsApp Image 2026-12-05 at 3.57.39 PM (3).jpeg",
    "Oppo Find N3 Flip": "WhatsApp Image 2026-12-05 at 3.57.39 PM (2).jpeg",
    "Oppo Find X7": "WhatsApp Image 2026-12-05 at 3.57.39 PM (1).jpeg",
    "Oppo K12x": "WhatsApp Image 2026-12-05 at 3.57.36 PM (3).jpeg",
    "Oppo Reno 11": "WhatsApp Image 2026-12-05 at 3.57.40 PM.jpeg",
    "Oppo Reno 11 Pro": "WhatsApp Image 2026-12-05 at 3.57.38 PM.jpeg",
    "Oppo Reno 12": "WhatsApp Image 2026-12-05 at 3.57.39 PM.jpeg",
    "Oppo Reno 12 Pro": "WhatsApp Image 2026-12-05 at 3.57.40 PM (2).jpeg",
}


def restart_showcase() -> None:
    st.session_state.showcase_started_at = time.monotonic()


with st.container(border=True):
    st.subheader("OPPO model showcase")

    @st.fragment(run_every="1s")
    def show_model_showcase() -> None:
        elapsed = min(
            time.monotonic() - st.session_state.showcase_started_at,
            showcase_duration,
        )
        remaining = max(0, showcase_duration - int(elapsed))
        model_index = min(
            int(elapsed * len(models) / showcase_duration),
            len(models) - 1,
        )
        model = models[model_index]
        model_data = df[df["Model"] == model]
        minutes, seconds = divmod(remaining, 60)

        st.metric("Time remaining", f"{minutes:02d}:{seconds:02d}", border=True)
        st.progress(
            elapsed / showcase_duration,
            text=f"Model {model_index + 1} of {len(models)}",
        )
        st.subheader(model)
        image_column, details_column = st.columns([1, 3], vertical_alignment="center")
        with image_column:
            image_path = IMAGE_DIR / model_images[model]
            st.image(
                str(image_path),
                alt=f"OPPO phone product image for {model}",
                width=250,
            )
        with details_column:
            with st.container(horizontal=True):
                st.metric("Units sold", f"{int(model_data['Sold'].sum()):,}", border=True)
                st.metric("Pending units", f"{int(model_data['Pending'].sum()):,}", border=True)
                st.metric("Revenue", f"Rs. {int(model_data['Revenue'].sum()):,}", border=True)
                st.metric("Profit", f"Rs. {int(model_data['Profit'].sum()):,}", border=True)

        if remaining == 0:
            st.success(f"Showcase complete: all {len(models)} models were shown.")

        st.button(
            "Restart 1-minute showcase",
            icon=":material/restart_alt:",
            on_click=restart_showcase,
        )

    show_model_showcase()

with st.sidebar:
    st.header("Filters")

    model_options = sorted(df["Model"].unique())
    selected_models = st.pills(
        "Models",
        model_options,
        selection_mode="multi",
        default=model_options,
    )

    date_min = df["Date"].min().date()
    date_max = df["Date"].max().date()
    date_range = st.date_input(
        "Date range",
        value=(date_min, date_max),
        min_value=date_min,
        max_value=date_max,
    )

    if len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = date_min, date_max

selected_models = selected_models or model_options
filtered = df[
    df["Model"].isin(selected_models)
    & df["Date"].between(pd.Timestamp(start_date), pd.Timestamp(end_date))
].copy()

total_sold = int(filtered["Sold"].sum())
total_pending = int(filtered["Pending"].sum())
total_revenue = int(filtered["Revenue"].sum())
total_profit = int(filtered["Profit"].sum())

with st.container(horizontal=True):
    st.metric(
        "Units sold",
        f"{total_sold:,}",
        border=True,
        chart_data=filtered.groupby("Month")["Sold"].sum().tail(6).tolist(),
        chart_type="bar",
    )
    st.metric(
        "Pending units",
        f"{total_pending:,}",
        border=True,
        chart_data=filtered.groupby("Month")["Pending"].sum().tail(6).tolist(),
        chart_type="bar",
    )
    st.metric(
        "Revenue",
        f"Rs. {total_revenue / 1_000_000:.2f}M",
        border=True,
        chart_data=filtered.groupby("Month")["Revenue"].sum().tail(6).tolist(),
        chart_type="line",
    )
    st.metric(
        "Profit",
        f"Rs. {total_profit / 1_000_000:.2f}M",
        border=True,
        chart_data=filtered.groupby("Month")["Profit"].sum().tail(6).tolist(),
        chart_type="line",
    )

monthly = (
    filtered.groupby(["Month", "MonthLabel"], as_index=False)[
        ["Revenue", "Profit", "Sold", "Pending"]
    ].sum()
    .sort_values("Month")
)

model_sales = (
    filtered.groupby("Model", as_index=False)["Sold"]
    .sum()
    .sort_values("Sold", ascending=False)
    .head(8)
)

top_models = (
    filtered.groupby("Model", as_index=False)[["Revenue", "Profit", "Sold"]]
    .sum()
    .sort_values("Revenue", ascending=False)
)

row1_left, row1_right = st.columns(2)

with row1_left:
    with st.container(border=True):
        st.subheader("Monthly revenue and profit")
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis", "valueFormatter": "Rs. {value}"},
                "legend": {"bottom": 0},
                "dataset": {"source": monthly.rename(columns={
                    "Revenue": "Revenue (Rs.)",
                    "Profit": "Profit (Rs.)",
                })},
                "xAxis": {"type": "category", "boundaryGap": False},
                "yAxis": {"type": "value"},
                "series": [
                    {
                        "type": "line",
                        "name": "Revenue (Rs.)",
                        "smooth": True,
                        "showSymbol": True,
                        "encode": {"x": "MonthLabel", "y": "Revenue (Rs.)"},
                    },
                    {
                        "type": "line",
                        "name": "Profit (Rs.)",
                        "smooth": True,
                        "showSymbol": True,
                        "encode": {"x": "MonthLabel", "y": "Profit (Rs.)"},
                    },
                ],
                "dataZoom": [{"type": "inside"}, {"type": "slider", "bottom": 28}],
            },
            alt="Monthly revenue and profit trend for the selected OPPO sales",
        )

with row1_right:
    with st.container(border=True):
        st.subheader("Top models by units sold")
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis"},
                "dataset": {"source": model_sales},
                "xAxis": {"type": "value"},
                "yAxis": {"type": "category"},
                "series": [
                    {
                        "type": "bar",
                        "encode": {"x": "Sold", "y": "Model"},
                    }
                ],
            },
            alt="Top eight OPPO models ranked by units sold",
            height=390,
        )

row2_left, row2_right = st.columns(2)

with row2_left:
    with st.container(border=True):
        st.subheader("Monthly sold versus pending")
        st.echarts_chart(
            {
                "tooltip": {"trigger": "axis"},
                "legend": {"bottom": 0},
                "dataset": {"source": monthly},
                "xAxis": {"type": "category"},
                "yAxis": {"type": "value"},
                "series": [
                    {
                        "type": "bar",
                        "name": "Sold",
                        "encode": {"x": "MonthLabel", "y": "Sold"},
                    },
                    {
                        "type": "bar",
                        "name": "Pending",
                        "encode": {"x": "MonthLabel", "y": "Pending"},
                    },
                ],
            },
            alt="Monthly comparison of sold and pending OPPO units",
            height=390,
        )

with row2_right:
    with st.container(border=True):
        st.subheader("Revenue by model")
        pie_data = top_models.head(8).rename(columns={"Revenue": "value", "Model": "name"})
        st.echarts_chart(
            {
                "tooltip": {"trigger": "item", "valueFormatter": "Rs. {value}"},
                "legend": {"orient": "vertical", "right": 5, "top": "middle"},
                "series": [
                    {
                        "type": "pie",
                        "radius": ["38%", "68%"],
                        "center": ["38%", "50%"],
                        "avoidLabelOverlap": True,
                        "data": pie_data[["name", "value"]].to_dict("records"),
                        "label": {"formatter": "{d}%"},
                    }
                ],
            },
            alt="Revenue share across the leading OPPO models",
            height=390,
        )

with st.container(border=True):
    st.subheader("Sales records")
    display_df = filtered.drop(columns=["index", "MonthLabel"], errors="ignore").sort_values("Date")
    st.dataframe(
        display_df,
        hide_index=True,
        column_config={
            "Date": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
            "Sold": st.column_config.NumberColumn("Sold", format="%d"),
            "Pending": st.column_config.NumberColumn("Pending", format="%d"),
            "SalePrice": st.column_config.NumberColumn("Sale price", format="Rs. %d"),
            "CostPrice": st.column_config.NumberColumn("Cost price", format="Rs. %d"),
            "Revenue": st.column_config.NumberColumn("Revenue", format="Rs. %d"),
            "Profit": st.column_config.NumberColumn("Profit", format="Rs. %d"),
            "Loss": st.column_config.NumberColumn("Loss", format="Rs. %d"),
        },
        alt="Filtered OPPO sales records",
        height=420,
    )

    st.download_button(
        "Download filtered data",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name="OPPO_sales_filtered.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )
