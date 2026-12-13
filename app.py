
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="NASA Web Server Analytics",
    page_icon="🌐",
    layout="wide"
)

# ---------------- LOAD DATA ----------------

DATA_DIR = Path("results")

@st.cache_data
def load_data():
    data = {
        "overview": pd.read_csv(DATA_DIR / "overall_statistics.csv"),
        "urls": pd.read_csv(DATA_DIR / "top_urls.csv"),
        "status": pd.read_csv(DATA_DIR / "status_analysis.csv"),
        "hourly": pd.read_csv(DATA_DIR / "hourly_traffic.csv"),
        "visitors": pd.read_csv(DATA_DIR / "top_visitors.csv"),
        "bandwidth": pd.read_csv(DATA_DIR / "bandwidth_analysis.csv")
    }
    return data

try:
    data = load_data()
except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()

overview = data["overview"]
urls = data["urls"]
status = data["status"]
hourly = data["hourly"]
visitors = data["visitors"]
bandwidth = data["bandwidth"]

# ---------------- SIDEBAR ----------------

st.sidebar.title("🌐 NASA Log Analytics")
st.sidebar.caption("Apache Spark + Spark SQL")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Traffic Analysis",
        "URL Analytics",
        "Server Analysis",
        "Visitor Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Dataset: NASA HTTP Access Logs\n\n"
    "Period: July–August 1995\n\n"
    "Processing: Apache PySpark"
)

# ---------------- HELPER ----------------

def format_number(value):
    return f"{int(value):,}"

# ---------------- OVERVIEW ----------------

if page == "Overview":

    st.title("🌐 Web Server Analytics Dashboard")
    st.caption("Analysis of NASA HTTP server access logs | July–August 1995")

    row = overview.iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Requests", format_number(row["total_requests"]))
    c2.metric("Unique Visitors", format_number(row["unique_visitors"]))
    c3.metric("Unique URLs", format_number(row["unique_urls"]))
    c4.metric("Active Days", format_number(row["active_days"]))

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("HTTP Status Distribution")

        fig = px.pie(
            status,
            names="status_category",
            values="total_requests",
            hole=0.55,
            title="Requests by Status Category"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Hourly Traffic")

        fig = px.area(
            hourly,
            x="request_hour",
            y="total_requests",
            title="Requests by Hour"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Bandwidth Summary")

    total_bytes = row["total_bytes_transferred"]

    st.metric(
        "Total Bandwidth Transferred",
        f"{total_bytes / (1024**3):,.2f} GB"
    )

# ---------------- TRAFFIC ANALYSIS ----------------

elif page == "Traffic Analysis":

    st.title("📈 Traffic Analysis")

    fig = px.line(
        hourly,
        x="request_hour",
        y="total_requests",
        markers=True,
        title="Hourly Request Distribution"
    )

    fig.update_xaxes(dtick=1, title="Hour of Day")
    fig.update_yaxes(title="Number of Requests")

    st.plotly_chart(fig, use_container_width=True)

    bandwidth["request_date"] = pd.to_datetime(bandwidth["request_date"])

    fig = px.line(
        bandwidth,
        x="request_date",
        y="total_MB",
        title="Daily Bandwidth Usage",
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- URL ANALYTICS ----------------

elif page == "URL Analytics":

    st.title("🔗 URL Analytics")

    st.subheader("Top 10 Most Requested URLs")

    fig = px.bar(
        urls.sort_values("request_count"),
        x="request_count",
        y="url",
        orientation="h",
        title="Most Popular Resources"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("URL Data")

    search = st.text_input("Search URL")

    filtered = urls[
        urls["url"].str.contains(search, case=False, na=False)
    ]

    st.dataframe(filtered, use_container_width=True)

    st.download_button(
        "Download URL Analytics",
        urls.to_csv(index=False),
        "url_analytics.csv",
        "text/csv"
    )

# ---------------- SERVER ANALYSIS ----------------

elif page == "Server Analysis":

    st.title("🖥️ Server Analysis")

    fig = px.bar(
        status,
        x="status",
        y="total_requests",
        color="status_category",
        title="HTTP Response Code Distribution",
        labels={
            "status": "HTTP Status Code",
            "total_requests": "Number of Requests"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Status Code Details")
    st.dataframe(status, use_container_width=True)

# ---------------- VISITOR ANALYTICS ----------------

elif page == "Visitor Analytics":

    st.title("👥 Visitor Analytics")

    st.subheader("Top 10 Most Active IP Addresses")

    fig = px.bar(
        visitors.sort_values("total_requests"),
        x="total_requests",
        y="ip_address",
        orientation="h",
        title="Most Active Visitors"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(visitors, use_container_width=True)

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "Developed using Apache Spark, Spark SQL, Python and Streamlit | "
    "M.Tech Big Data Analytics Project"
)
