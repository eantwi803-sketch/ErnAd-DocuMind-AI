import streamlit as st
from utils.ai_helper import ask_groq
from utils.excel_utils import csv_text_to_excel

def render():
    st.markdown("<div class='section-header'>⬡ Text → Excel</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Paste any raw information — AI structures it into a clean Excel spreadsheet</div>", unsafe_allow_html=True)

    user_input = st.text_area(
        "Paste your raw data, list, or information here",
        height=220,
        placeholder="Example:\nName: Kofi, Age: 28, Department: Sales, Salary: 3000"
    )

    if st.button("Generate Excel File"):
        if not user_input.strip():
            st.warning("Please paste some data first.")
            return
        with st.spinner("AI is structuring your data..."):
            csv_output = ask_groq(
                f"Convert this information into clean CSV format with proper headers:\n\n{user_input}",
                system="You are a data structuring expert. Output ONLY valid CSV data with headers. No explanations, no markdown fences, no extra text. Just raw CSV."
            )
            st.write("DEBUG - AI returned:", repr(csv_output))
            if csv_output:
                excel_bytes = csv_text_to_excel(csv_output)
                st.write("DEBUG - Excel bytes length:", len(excel_bytes))
                if excel_bytes:
                    st.success("Excel file ready!")
                    st.download_button(
                        label="Download Excel File",
                        data=excel_bytes,
                        file_name="ernad_output.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                else:
                    st.error("Could not generate Excel. Try rephrasing your input.")
            else:
                st.error("AI returned nothing.")