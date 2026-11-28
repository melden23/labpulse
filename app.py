
import streamlit as st
import pandas as pd
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="LabPulse | Monitoring Dashboard",
    layout="wide"
)

#load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("labpulse.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df

df = load_data()

#custom styling
st.markdown("""
<style>
    .block-container {
        padding-top: 1.5rem;
    }

    [data-testid="stMetric"] {
        background-color: rgba(128, 128, 128, 0.08);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }
</style>
""", unsafe_allow_html=True)

#dashboar navigation
st.sidebar.title("LabPulse Navigation")

selected_page = st.sidebar.radio(
    "Navigate to",
    [
        "Overview Dashboard",
        "System Monitoring",
        "Performance Analytics",
        "Historical Analysis",
        "Anomaly Detection"
    ]
)


#system monitoring
if selected_page == "System Monitoring":

    st.title("🖥️ Individual System Monitoring")
    st.caption("Detailed performance analysis of individual computers")

    st.divider()

    #Select computer
    computer_list = sorted(df["computer_id"].unique())

    selected_pc = st.selectbox(
        "Select Computer",
        computer_list
    )

    #Filter selected computer
    pc_df = df[df["computer_id"] == selected_pc].copy()
    pc_df = pc_df.sort_values("timestamp")

    #Latest system record
    latest = pc_df.iloc[-1]

    st.subheader(f"Performance Overview: {selected_pc}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "CPU Usage",
        f"{latest['cpu_usage_pct']:.1f}%"
    )

    col2.metric(
        "RAM Usage",
        f"{latest['ram_usage_pct']:.1f}%"
    )

    col3.metric(
        "Disk Usage",
        f"{latest['disk_usage_pct']:.1f}%"
    )

    col4.metric(
        "Temperature",
        f"{latest['temperature_c']:.1f} °C"
    )

    st.divider()

    #System information
    st.subheader("System Information")

    col1, col2, col3 = st.columns(3)

    col1.write(f"**Laboratory:** {latest['lab_name']}")
    col2.write(f"**Operating System:** {latest['operating_system']}")
    col3.write(f"**System Status:** {latest['system_status']}")

    col1, col2, col3 = st.columns(3)

    col1.write(
        f"**Available Memory:** {latest['memory_available_gb']:.2f} GB"
    )

    col2.write(
        f"**Network Usage:** {latest['network_usage_mbps']:.2f} Mbps"
    )

    col3.write(
        f"**Uptime:** {latest['uptime_hours']:.1f} hours"
    )

    st.divider()

    #CPU history
    st.subheader("CPU Utilization History")

    cpu_fig = px.line(
        pc_df,
        x="timestamp",
        y="cpu_usage_pct",
        title="CPU Usage Over Time",
        template="plotly_white",
        color_discrete_sequence=["#2563EB"]
    )

    cpu_fig.update_layout(yaxis_title="CPU Usage (%)")

    st.plotly_chart(cpu_fig, use_container_width=True)

    # RAM history
    st.subheader("RAM Utilization History")

    ram_fig = px.line(
        pc_df,
        x="timestamp",
        y="ram_usage_pct",
        title="RAM Usage Over Time",
        template="plotly_white",
        color_discrete_sequence=["#0D9488"]
    )

    ram_fig.update_layout(yaxis_title="RAM Usage (%)")

    st.plotly_chart(ram_fig, use_container_width=True)

    # Temperature and disk history
    col1, col2 = st.columns(2)

    with col1:

        temp_fig = px.line(
            pc_df,
            x="timestamp",
            y="temperature_c",
            title="Temperature History",
            template="plotly_white",
            color_discrete_sequence=["#F59E0B"]
        )

        st.plotly_chart(temp_fig, use_container_width=True)

    with col2:

        disk_fig = px.line(
            pc_df,
            x="timestamp",
            y="disk_usage_pct",
            title="Disk Utilization History",
            template="plotly_white",
            color_discrete_sequence=["#8B5CF6"]
        )

        st.plotly_chart(disk_fig, use_container_width=True)

    # Stop execution so the overview dashboard is not displayed
    st.stop()

# performance analytics page

if selected_page == "Performance Analytics":

    st.title("📊 Performance Analytics")
    st.caption("Compare computer and laboratory performance")

    st.divider()

    # Laboratory filter
    selected_lab = st.selectbox(
        "Select Laboratory",
        ["All Labs"] + sorted(df["lab_name"].unique().tolist())
    )

    if selected_lab == "All Labs":
        analytics_df = df.copy()
    else:
        analytics_df = df[df["lab_name"] == selected_lab].copy()

    if analytics_df.empty:
        st.warning("No data available for the selected laboratory.")
        st.stop()

    # performance summary

    st.subheader("Performance Summary")

    highest_cpu = (
        analytics_df.groupby("computer_id")["cpu_usage_pct"]
        .mean()
        .idxmax()
    )

    highest_ram = (
        analytics_df.groupby("computer_id")["ram_usage_pct"]
        .mean()
        .idxmax()
    )

    highest_cpu_value = analytics_df[
        analytics_df["computer_id"] == highest_cpu
    ]["cpu_usage_pct"].mean()

    highest_ram_value = analytics_df[
        analytics_df["computer_id"] == highest_ram
    ]["ram_usage_pct"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Highest CPU Computer",
        highest_cpu,
        f"{highest_cpu_value:.1f}%"
    )

    col2.metric(
        "Highest RAM Computer",
        highest_ram,
        f"{highest_ram_value:.1f}%"
    )

    col3.metric(
        "Average Temperature",
        f"{analytics_df['temperature_c'].mean():.1f} °C"
    )

    st.divider()

    # cpu by lab

    st.subheader("CPU Utilization by Laboratory")

    cpu_lab = (
        analytics_df.groupby("lab_name", as_index=False)
        ["cpu_usage_pct"].mean()
    )

    fig = px.bar(
        cpu_lab,
        x="lab_name",
        y="cpu_usage_pct",
        title="Average CPU Usage by Laboratory",
        color="cpu_usage_pct",
        color_continuous_scale="Blues",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    # ram by lab

    st.subheader("RAM Utilization by Laboratory")

    ram_lab = (
        analytics_df.groupby("lab_name", as_index=False)
        ["ram_usage_pct"].mean()
    )

    fig = px.bar(
        ram_lab,
        x="lab_name",
        y="ram_usage_pct",
        title="Average RAM Usage by Laboratory",
        color="ram_usage_pct",
        color_continuous_scale="Teal",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    # computer performance comparison

    st.divider()

    st.subheader("Computer Performance Comparison")

    computer_comparison = (
        analytics_df.groupby("computer_id", as_index=False)
        .agg(
            CPU=("cpu_usage_pct", "mean"),
            RAM=("ram_usage_pct", "mean")
        )
    )

    comparison_fig = px.bar(
        computer_comparison,
        x="computer_id",
        y=["CPU", "RAM"],
        barmode="group",
        title="CPU vs RAM Usage by Computer",
        template="plotly_dark",
        color_discrete_sequence=["#3B82F6", "#14B8A6"]
    )

    st.plotly_chart(comparison_fig, use_container_width=True)

   #cpu usage distribution

    st.subheader("CPU Usage Distribution")

    histogram_fig = px.histogram(
        analytics_df,
        x="cpu_usage_pct",
        nbins=20,
        title="Distribution of CPU Utilization",
        template="plotly_dark",
        color_discrete_sequence=["#6366F1"]
    )

    st.plotly_chart(histogram_fig, use_container_width=True)

   #disk read vs write

    st.divider()

    st.subheader("Disk Activity Analysis")

    disk_data = (
        analytics_df.groupby("computer_id", as_index=False)
        .agg(
            Disk_Read=("disk_read_mbps", "mean"),
            Disk_Write=("disk_write_mbps", "mean")
        )
    )

    disk_fig = px.bar(
        disk_data,
        x="computer_id",
        y=["Disk_Read", "Disk_Write"],
        barmode="group",
        title="Average Disk Read vs Write Speed",
        template="plotly_dark",
        color_discrete_sequence=["#F59E0B", "#10B981"]
    )

    st.plotly_chart(disk_fig, use_container_width=True)

  #temperature comparison

    st.subheader("Computer Temperature Comparison")

    temperature_data = (
        analytics_df.groupby("computer_id", as_index=False)
        ["temperature_c"].mean()
        .sort_values("temperature_c", ascending=False)
    )

    temp_fig = px.bar(
        temperature_data,
        x="computer_id",
        y="temperature_c",
        title="Average Temperature by Computer",
        template="plotly_dark",
        color="temperature_c",
        color_continuous_scale="Oranges"
    )

    st.plotly_chart(temp_fig, use_container_width=True)

 #system status distribution

    st.divider()

    st.subheader("System Status Distribution")

    status_data = (
        analytics_df["system_status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = ["Status", "Count"]

    status_fig = px.pie(
        status_data,
        names="Status",
        values="Count",
        hole=0.5,
        title="Computer Health Distribution",
        template="plotly_dark",
        color="Status",
        color_discrete_map={
            "Normal": "#22C55E",
            "Warning": "#F59E0B",
            "Critical": "#EF4444"
        }
    )

    st.plotly_chart(status_fig, use_container_width=True)

    st.stop()

if selected_page == "Historical Analysis":

    st.title("📅 Historical Analysis")
    st.caption("Analyse system performance trends over a selected time period")

    st.divider()

    # Date range filter
    min_date = df["timestamp"].min().date()
    max_date = df["timestamp"].max().date()

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            value=min_date,
            min_value=min_date,
            max_value=max_date
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            value=max_date,
            min_value=min_date,
            max_value=max_date
        )

    if start_date > end_date:
        st.error("Start date cannot be later than end date.")
        st.stop()

    # Filter dataset by selected dates
    history_df = df[
        (df["timestamp"].dt.date >= start_date) &
        (df["timestamp"].dt.date <= end_date)
    ].copy()

    if history_df.empty:
        st.warning("No historical records found for this date range.")
        st.stop()

    st.divider()

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Records",
        len(history_df)
    )

    col2.metric(
        "Average CPU Usage",
        f"{history_df['cpu_usage_pct'].mean():.1f}%"
    )

    col3.metric(
        "Average RAM Usage",
        f"{history_df['ram_usage_pct'].mean():.1f}%"
    )

    col4.metric(
        "Average Temperature",
        f"{history_df['temperature_c'].mean():.1f} °C"
    )

    st.divider()

    # Computer filter
    selected_pc = st.selectbox(
        "Select Computer",
        ["All Computers"] + sorted(history_df["computer_id"].unique().tolist())
    )

    if selected_pc != "All Computers":
        chart_df = history_df[
            history_df["computer_id"] == selected_pc
        ]
    else:
        chart_df = history_df

    st.subheader("CPU Usage Trend")

    cpu_history = chart_df.groupby(
        chart_df["timestamp"].dt.date,
        as_index=False
    )["cpu_usage_pct"].mean()

    cpu_fig = px.line(
        cpu_history,
        x="timestamp",
        y="cpu_usage_pct",
        markers=True,
        title="Average CPU Usage Over Time",
        template="plotly_dark",
        color_discrete_sequence=["#3B82F6"]
    )

    cpu_fig.update_layout(yaxis_title="CPU Usage (%)")
    st.plotly_chart(cpu_fig, use_container_width=True)

    st.subheader("RAM Usage Trend")

    ram_history = chart_df.groupby(
        chart_df["timestamp"].dt.date,
        as_index=False
    )["ram_usage_pct"].mean()

    ram_fig = px.line(
        ram_history,
        x="timestamp",
        y="ram_usage_pct",
        markers=True,
        title="Average RAM Usage Over Time",
        template="plotly_dark",
        color_discrete_sequence=["#14B8A6"]
    )

    ram_fig.update_layout(yaxis_title="RAM Usage (%)")
    st.plotly_chart(ram_fig, use_container_width=True)

    # Temperature trend
    st.subheader("Temperature Trend")

    temp_history = chart_df.groupby(
        chart_df["timestamp"].dt.date,
        as_index=False
    )["temperature_c"].mean()

    temp_fig = px.line(
        temp_history,
        x="timestamp",
        y="temperature_c",
        markers=True,
        title="Average Temperature Over Time",
        template="plotly_dark",
        color_discrete_sequence=["#F59E0B"]
    )

    temp_fig.update_layout(yaxis_title="Temperature (°C)")
    st.plotly_chart(temp_fig, use_container_width=True)

    # Historical system status
    st.subheader("System Status History")

    status_history = (
        chart_df.groupby("system_status")
        .size()
        .reset_index(name="Count")
    )

    status_fig = px.pie(
        status_history,
        names="system_status",
        values="Count",
        hole=0.5,
        title="System Status Distribution",
        template="plotly_dark",
        color="system_status",
        color_discrete_map={
            "Normal": "#22C55E",
            "Warning": "#F59E0B",
            "Critical": "#EF4444"
        }
    )

    st.plotly_chart(status_fig, use_container_width=True)

    st.stop()

if selected_page == "Anomaly Detection":

    st.title("🚨 Anomaly Detection")
    st.caption("Identify unusual system behaviour and performance readings")

    st.divider()

    # Separate normal and anomalous records
    anomaly_df = df[df["is_anomaly"] == 1].copy()

    total_records = len(df)
    total_anomalies = len(anomaly_df)
    normal_records = total_records - total_anomalies

    anomaly_percentage = (
        (total_anomalies / total_records) * 100
        if total_records > 0 else 0
    )

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", total_records)
    col2.metric("Anomalies Detected", total_anomalies)
    col3.metric("Normal Records", normal_records)
    col4.metric("Anomaly Rate", f"{anomaly_percentage:.1f}%")

    st.divider()

    # Anomalies by computer
    st.subheader("Anomalies by Computer")

    if not anomaly_df.empty:

        computer_anomalies = (
            anomaly_df.groupby("computer_id")
            .size()
            .reset_index(name="Anomaly Count")
            .sort_values("Anomaly Count", ascending=False)
        )

        anomaly_fig = px.bar(
            computer_anomalies,
            x="computer_id",
            y="Anomaly Count",
            title="Number of Anomalies Detected per Computer",
            template="plotly_dark",
            color="Anomaly Count",
            color_continuous_scale="Reds"
        )

        st.plotly_chart(anomaly_fig, use_container_width=True)

        st.divider()

        # Anomaly distribution by laboratory
        st.subheader("Anomalies by Laboratory")

        lab_anomalies = (
            anomaly_df.groupby("lab_name")
            .size()
            .reset_index(name="Anomaly Count")
        )

        lab_fig = px.pie(
            lab_anomalies,
            names="lab_name",
            values="Anomaly Count",
            hole=0.5,
            title="Anomaly Distribution Across Laboratories",
            template="plotly_dark"
        )

        st.plotly_chart(lab_fig, use_container_width=True)

        st.divider()

        # Anomaly records
        st.subheader("Anomaly Records")

        selected_lab = st.selectbox(
            "Filter by Laboratory",
            ["All Labs"] + sorted(anomaly_df["lab_name"].unique().tolist())
        )

        filtered_anomalies = anomaly_df.copy()

        if selected_lab != "All Labs":
            filtered_anomalies = filtered_anomalies[
                filtered_anomalies["lab_name"] == selected_lab
            ]

        display_columns = [
            "timestamp",
            "computer_id",
            "lab_name",
            "cpu_usage_pct",
            "ram_usage_pct",
            "disk_usage_pct",
            "temperature_c",
            "system_status"
        ]

        st.dataframe(
            filtered_anomalies[display_columns].sort_values(
                "timestamp", ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No anomalies detected in the dataset.")

    st.stop()


#header

st.title("💻 LabPulse")
st.subheader("Computer Laboratory Performance Monitoring System")

st.caption(
    "Monitor system performance, analyse resource utilization "
    "and identify abnormal computer behaviour."
)

st.divider()

#siderbar filters

st.sidebar.title("Dashboard Filters")

labs = ["All Labs"] + sorted(df["lab_name"].unique().tolist())

selected_lab = st.sidebar.selectbox(
    "Select Laboratory",
    labs
)

if selected_lab == "All Labs":
    filtered_df = df.copy()
else:
    filtered_df = df[df["lab_name"] == selected_lab].copy()

computers = ["All Computers"] + sorted(
    filtered_df["computer_id"].unique().tolist()
)

selected_computer = st.sidebar.selectbox(
    "Select Computer",
    computers
)

if selected_computer != "All Computers":
    filtered_df = filtered_df[
        filtered_df["computer_id"] == selected_computer
    ]

statuses = ["All Statuses"] + sorted(
    filtered_df["system_status"].unique().tolist()
)

selected_status = st.sidebar.selectbox(
    "System Status",
    statuses
)

if selected_status != "All Statuses":
    filtered_df = filtered_df[
        filtered_df["system_status"] == selected_status
    ]

st.sidebar.divider()
st.sidebar.caption("LabPulse | Performance Analytics")

#KPI
st.subheader("System Overview")

total_computers = filtered_df["computer_id"].nunique()
total_labs = filtered_df["lab_name"].nunique()

avg_cpu = filtered_df["cpu_usage_pct"].mean()
avg_ram = filtered_df["ram_usage_pct"].mean()

critical_systems = filtered_df[
    filtered_df["system_status"] == "Critical"
]["computer_id"].nunique()

warning_systems = filtered_df[
    filtered_df["system_status"] == "Warning"
]["computer_id"].nunique()

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Computers", total_computers)
col2.metric("Laboratories", total_labs)
col3.metric("Average CPU", f"{avg_cpu:.1f}%")
col4.metric("Average RAM", f"{avg_ram:.1f}%")
col5.metric("Critical Systems", critical_systems)

st.divider()

#cpu and ram trends

st.subheader("Resource Utilization Trends")

trend_df = (
    filtered_df.groupby("timestamp", as_index=False)
    [["cpu_usage_pct", "ram_usage_pct"]]
    .mean()
    .sort_values("timestamp")
)

col1, col2 = st.columns(2)

with col1:
    cpu_fig = px.line(
        trend_df,
        x="timestamp",
        y="cpu_usage_pct",
        title="CPU Utilization Over Time",
        labels={
            "timestamp": "Time",
            "cpu_usage_pct": "CPU Usage (%)"
        }
    )

    cpu_fig.update_layout(
        hovermode="x unified",
        yaxis_range=[0, 100]
    )

    st.plotly_chart(cpu_fig, use_container_width=True)

with col2:
    ram_fig = px.line(
        trend_df,
        x="timestamp",
        y="ram_usage_pct",
        title="RAM Utilization Over Time",
        labels={
            "timestamp": "Time",
            "ram_usage_pct": "RAM Usage (%)"
        }
    )

    ram_fig.update_layout(
        hovermode="x unified",
        yaxis_range=[0, 100]
    )

    st.plotly_chart(ram_fig, use_container_width=True)

#system health distribution

st.divider()
st.subheader("System Health Analysis")

col1, col2 = st.columns(2)

with col1:
    status_counts = (
        filtered_df["system_status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = ["Status", "Count"]

    health_fig = px.pie(
        status_counts,
        names="Status",
        values="Count",
        hole=0.55,
        title="System Health Distribution"
    )

    st.plotly_chart(health_fig, use_container_width=True)

with col2:
    computer_usage = (
        filtered_df.groupby("computer_id", as_index=False)
        ["cpu_usage_pct"].mean()
        .sort_values("cpu_usage_pct", ascending=False)
        .head(10)
    )

    usage_fig = px.bar(
        computer_usage,
        x="computer_id",
        y="cpu_usage_pct",
        title="Top 10 Computers by Average CPU Usage",
        labels={
            "computer_id": "Computer",
            "cpu_usage_pct": "Average CPU Usage (%)"
        }
    )

    st.plotly_chart(usage_fig, use_container_width=True)

#cpu vs ram relationship

st.divider()
st.subheader("CPU vs RAM Utilization")

scatter_fig = px.scatter(
    filtered_df,
    x="cpu_usage_pct",
    y="ram_usage_pct",
    color="system_status",
    hover_data=["computer_id", "lab_name"],
    title="Relationship Between CPU and RAM Usage"
)

st.plotly_chart(scatter_fig, use_container_width=True)

#computer performance table

st.divider()
st.subheader("Computer Performance Details")

table_df = (
    filtered_df.groupby(
        ["computer_id", "lab_name", "operating_system"],
        as_index=False
    )
    .agg(
        Average_CPU=("cpu_usage_pct", "mean"),
        Average_RAM=("ram_usage_pct", "mean"),
        Average_Temperature=("temperature_c", "mean"),
        Average_Disk=("disk_usage_pct", "mean")
    )
)

table_df = table_df.round(2)

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True
)

#dataset information

with st.expander("Dataset Information"):
    st.write("Number of records:", len(filtered_df))
    st.write("Number of columns:", len(filtered_df.columns))
    st.write(
        "Date range:",
        filtered_df["timestamp"].min(),
        "to",
        filtered_df["timestamp"].max()
    )

  
