import streamlit as st
import pandas as pd
import io
from io import StringIO
from utils.ai_helper import ask_groq
from utils.excel_utils import read_excel
from utils.pdf_utils import text_to_pdf

def render():
    st.markdown("<div class='section-header'>📊 Chart Generator</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Paste data or upload Excel — AI picks the best chart and explains the insights</div>", unsafe_allow_html=True)

    # ── Input Method ──
    input_method = st.radio(
        "How do you want to provide data?",
        ["📝 Paste CSV/Text Data", "📂 Upload Excel File"],
        horizontal=True
    )

    df = None
    raw_data = ""

    # ── Paste Data ──
    if input_method == "📝 Paste CSV/Text Data":
        raw_data = st.text_area(
            "Paste your data here (CSV format works best)",
            height=180,
            placeholder="Month,Sales,Expenses,Profit\nJanuary,15000,8000,7000\nFebruary,18000,9000,9000\nMarch,22000,10000,12000\nApril,19000,8500,10500"
        )
        if raw_data.strip():
            try:
                df = pd.read_csv(StringIO(raw_data))
                st.markdown("**Preview:**")
                st.dataframe(df, use_container_width=True)
            except Exception as e:
                st.error(f"Could not parse data: {str(e)}")

    # ── Upload Excel ──
    else:
        excel_file = st.file_uploader("Upload Excel File", type=["xlsx"])
        if excel_file:
            try:
                df = pd.read_excel(excel_file)
                raw_data = df.to_csv(index=False)
                st.markdown("**Preview:**")
                st.dataframe(df, use_container_width=True)
            except Exception as e:
                st.error(f"Could not read Excel file: {str(e)}")

    if df is not None:
        st.markdown("---")

        # ── Chart Options ──
        col1, col2 = st.columns(2)
        with col1:
            chart_mode = st.selectbox(
                "Chart Selection",
                ["🤖 Let AI decide best chart", "📊 I'll choose manually"]
            )
        with col2:
            color_theme = st.selectbox(
                "Color Theme",
                ["Green (ErnAd Default)", "Blue", "Orange", "Purple", "Red"]
            )

        manual_chart = None
        if "manually" in chart_mode:
            manual_chart = st.selectbox(
                "Choose Chart Type",
                ["Bar Chart", "Line Chart", "Pie Chart", "Area Chart", "Scatter Plot", "Horizontal Bar"]
            )

        x_col = None
        y_cols = None
        columns = list(df.columns)

        col3, col4 = st.columns(2)
        with col3:
            x_col = st.selectbox("X-Axis (Categories/Labels)", columns)
        with col4:
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            if numeric_cols:
                y_cols = st.multiselect(
                    "Y-Axis (Values — pick one or more)",
                    numeric_cols,
                    default=[numeric_cols[0]] if numeric_cols else []
                )

        also_get_insights = st.checkbox("📋 Get AI Insights about this data", value=True)
        also_export = st.checkbox("📄 Export chart insights as PDF report")

        # ── Generate Button ──
        if st.button("📊 Generate Chart"):
            if not y_cols:
                st.warning("Please select at least one Y-axis column.")
                return

            # ── Get AI recommendation ──
            if "AI decide" in chart_mode:
                with st.spinner("AI is analysing your data..."):
                    ai_recommendation = ask_groq(
                        f"""Analyse this data and recommend the single best chart type from this list:
Bar Chart, Line Chart, Pie Chart, Area Chart, Scatter Plot, Horizontal Bar.

Data columns: {list(df.columns)}
Sample data:
{raw_data[:2000]}

Reply with ONLY the chart type name. Nothing else.""",
                        system="You are a data visualization expert. Recommend the single most appropriate chart type based on the data structure."
                    )
                    chart_type = ai_recommendation.strip()
                    st.info(f"🤖 AI recommends: **{chart_type}**")
            else:
                chart_type = manual_chart

            # ── Color mapping ──
            color_map = {
                "Green (ErnAd Default)": ["#c8f560", "#a0d040", "#6aaa00", "#3d7a00", "#1a4000"],
}