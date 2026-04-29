import streamlit as st
import pandas as pd
import io
import zipfile
from utils.ai_helper import ask_groq
from utils.excel_utils import read_excel_rows
from utils.pdf_utils import text_to_pdf

def render():
    st.markdown("<div class='section-header'>◧ Excel → PDF</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload an Excel file — AI generates a formatted PDF document for every single row</div>", unsafe_allow_html=True)

    # ── Document Type Selector ──
    doc_type = st.selectbox(
        "What type of document should each row become?",
        [
            "🏆 Certificate of Achievement",
            "🧾 Invoice / Receipt",
            "🪪 Employee ID Card",
            "📨 Personalised Letter",
            "📋 Individual Report",
            "📦 Product Description Sheet",
            "🤝 Client Profile",
            "🎓 Student Result Slip",
            "🏥 Patient Record",
            "📝 Custom Document",
        ]
    )

    custom_instructions = ""
    if "Custom" in doc_type:
        custom_instructions = st.text_area(
            "Describe what each document should contain and look like",
            height=100,
            placeholder="Example: Generate a formal job offer letter using the Name, Position, Salary, and Start Date columns..."
        )

    # ── File Upload ──
    excel_file = st.file_uploader(
        "Upload Excel File (.xlsx)",
        type=["xlsx"]
    )

    if excel_file:
        # ── Preview the data ──
        try:
            df = pd.read_excel(excel_file)
            st.markdown("**📊 Data Preview:**")
            st.dataframe(df.head(5), use_container_width=True)
            total_rows = len(df)
            total_cols = len(df.columns)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rows", total_rows)
            with col2:
                st.metric("Total Columns", total_cols)
            with col3:
                st.metric("PDFs to Generate", total_rows)

            if total_rows > 50:
                st.warning(f"⚠️ Your file has {total_rows} rows. Only the first 50 will be processed in one batch.")
                total_rows = 50

        except Exception as e:
            st.error(f"Could not read Excel file: {str(e)}")
            return

        st.markdown("---")

        # ── Options ──
        col_a, col_b = st.columns(2)
        with col_a:
            add_header = st.checkbox("Add ErnAd DocuMind AI header to each PDF", value=True)
        with col_b:
            merge_all = st.checkbox("Also merge all into one big PDF", value=False)

        # ── Generate Button ──
        if st.button(f"◧ Generate {total_rows} PDF Documents"):
            progress = st.progress(0)
            status = st.empty()
            all_pdf_bytes = {}
            merged_text = ""
            errors = []

            # Reset file pointer
            excel_file.seek(0)
            rows = read_excel_rows(excel_file)
            rows = rows[:50]

            for i, row in enumerate(rows):
                status.markdown(f"⚙️ Generating document {i+1} of {len(rows)}...")

                try:
                    # Build row description for AI
                    row_data = "\n".join([f"{k}: {v}" for k, v in row.items()])

                    # Choose system prompt based on doc type
                    if "Certificate" in doc_type:
                        system_prompt = "You are a certificate designer. Create a formal, elegant certificate of achievement using the provided data. Include decorative elements using text characters. Make it look official and professional."
                        user_prompt = f"""Create a Certificate of Achievement using this data:

{row_data}

Format it beautifully with:
- Centered title
- Formal language
- All relevant fields filled in
- Date if available
- A formal closing statement"""

                    elif "Invoice" in doc_type:
                        system_prompt = "You are an invoice generator. Create a professional invoice or receipt using the provided data."
                        user_prompt = f"""Create a professional Invoice/Receipt using this data:

{row_data}

Include:
- Invoice header with company info if available
- Itemized breakdown
- Total amounts
- Payment terms if available
- Thank you note at bottom"""

                    elif "ID Card" in doc_type:
                        system_prompt = "You are an ID card document generator. Create a formatted employee or member ID card document."
                        user_prompt = f"""Create an Employee ID Card document using this data:

{row_data}

Include:
- Full name prominently
- Position/Role
- Department if available
- ID number if available
- Contact info if available
- Issue date if available"""

                    elif "Letter" in doc_type:
                        system_prompt = "You are a professional letter writer. Create a formal personalised letter."
                        user_prompt = f"""Write a formal personalised letter using this data:

{row_data}

Include:
- Proper letter formatting
- Date
- Recipient details
- Professional body
- Formal closing"""

                    elif "Result Slip" in doc_type:
                        system_prompt = "You are an academic result slip generator. Create formal student result documents."
                        user_prompt = f"""Create a Student Result Slip using this data:

{row_data}

Include:
- Student name and ID
- Subjects and scores
- Grade/GPA if calculable
- Pass/Fail status
- Remarks"""

                    elif "Patient" in doc_type:
                        system_prompt = "You are a medical record formatter. Create a clean patient record document."
                        user_prompt = f"""Create a Patient Record document using this data:

{row_data}

Include:
- Patient details
- Medical information provided
- Date
- Formatted professionally"""

                    elif "Custom" in doc_type:
                        system_prompt = "You are a professional document generator. Follow the user's custom instructions exactly."
                        user_prompt = f"""Generate a document using these instructions:
{custom_instructions}

Data for this document:
{row_data}"""

                    else:
                        system_prompt = "You are a professional document generator. Create a well-formatted document from the provided data."
                        user_prompt = f"""Create a professional {doc_type.replace('📦', '').replace('🤝', '').replace('📋', '').strip()} document using this data:

{row_data}

Make it look professional, well-structured, and complete."""

                    # Generate document content with AI
                    doc_content = ask_groq(user_prompt, system=system_prompt)

                    if doc_content:
                        # Add header if requested
                        if add_header:
                            header = f"ErnAd DocuMind AI — Generated Document\n{'='*50}\n\n"
                            doc_content = header + doc_content

                        # Convert to PDF
                        # Get a good filename from first column value
                        first_value = str(list(row.values())[0]).replace(" ", "_").replace("/", "-")
                        filename = f"document_{i+1}_{first_value}.pdf"

                        pdf_bytes = text_to_pdf(
                            doc_content,
                            title=doc_type.split(" ", 1)[1] if " " in doc_type else doc_type
                        )
                        all_pdf_bytes[filename] = pdf_bytes
                        merged_text += f"\n\n{'='*60}\nDOCUMENT {i+1}\n{'='*60}\n\n{doc_content}\n"
                    else:
                        errors.append(f"Row {i+1} — AI did not return content")

                except Exception as e:
                    errors.append(f"Row {i+1} — {str(e)}")

                progress.progress((i + 1) / len(rows))

            # ── Done ──
            status.markdown("✅ All documents generated!")
            progress.progress(1.0)

            # ── Show errors ──
            if errors:
                st.warning(f"⚠️ {len(errors)} row(s) had issues:")