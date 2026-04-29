import streamlit as st
import base64
import io
import pandas as pd
from utils.ai_helper import ask_groq
from utils.excel_utils import csv_text_to_excel
from utils.pdf_utils import text_to_pdf

def render():
    st.markdown("<div class='section-header'>🧾 Invoice Scanner</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload receipts or invoices — AI extracts every detail into a clean Excel spreadsheet automatically</div>", unsafe_allow_html=True)

    # ── Input Method ──
    input_method = st.radio(
        "How are you providing the invoice?",
        [
            "📄 Upload PDF Invoice",
            "📝 Paste Invoice Text",
            "📋 Type Invoice Details Manually",
        ],
        horizontal=True
    )

    invoice_text = ""

    # ════════════════════════════════════════
    # INPUT — PDF Upload
    # ════════════════════════════════════════
    if input_method == "📄 Upload PDF Invoice":
        st.info("Upload a PDF invoice or scanned receipt. For best results use clear, text-based PDFs.")

        uploaded_files = st.file_uploader(
            "Upload Invoice PDF(s)",
            type=["pdf"],
            accept_multiple_files=True
        )

        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} invoice(s) uploaded")

            from utils.pdf_utils import read_pdf_text
            all_texts = []
            for f in uploaded_files:
                text = read_pdf_text(f)
                if text.strip():
                    all_texts.append(f"=== INVOICE: {f.name} ===\n{text}")
                else:
                    st.warning(f"⚠️ Could not extract text from {f.name}")

            if all_texts:
                invoice_text = "\n\n".join(all_texts)

    # ════════════════════════════════════════
    # INPUT — Paste Text
    # ════════════════════════════════════════
    elif input_method == "📝 Paste Invoice Text":
        invoice_text = st.text_area(
            "Paste your invoice or receipt text here",
            height=250,
            placeholder="""Example:
SHOPRITE GHANA LTD
Receipt No: RCP-20250115-004
Date: 15 January 2025

Items:
- Basmati Rice 5kg x2 @ GHS 85.00 = GHS 170.00
- Vegetable Oil 3L x1 @ GHS 45.00 = GHS 45.00
- Tomato Paste 400g x3 @ GHS 12.00 = GHS 36.00

Subtotal: GHS 251.00
VAT (15%): GHS 37.65
TOTAL: GHS 288.65
Payment: MTN MoMo
Thank you for shopping with us!"""
        )

    # ════════════════════════════════════════
    # INPUT — Manual Entry
    # ════════════════════════════════════════
    else:
        st.markdown("**Fill in the invoice details:**")
        col1, col2 = st.columns(2)
        with col1:
            vendor = st.text_input("Vendor / Company Name")
            invoice_num = st.text_input("Invoice / Receipt Number")
            invoice_date = st.date_input("Invoice Date")
        with col2:
            currency = st.selectbox("Currency", ["GHS", "USD", "EUR", "GBP", "AED", "NGN", "KES"])
            payment_method = st.selectbox("Payment Method", ["Cash", "Card", "Mobile Money", "Bank Transfer", "Cheque", "Other"])
            tax_rate = st.number_input("Tax / VAT Rate (%)", min_value=0.0, max_value=50.0, value=0.0)

        st.markdown("**Add Line Items:**")
        num_items = st.number_input("How many items?", min_value=1, max_value=30, value=3)

        items = []
        for i in range(int(num_items)):
            st.markdown(f"*Item {i+1}*")
            c1, c2, c3 = st.columns(3)
            with c1:
                name = st.text_input(f"Item Name", key=f"item_name_{i}")
            with c2:
                qty = st.number_input(f"Quantity", min_value=0.0, key=f"item_qty_{i}")
            with c3:
                price = st.number_input(f"Unit Price ({currency})", min_value=0.0, key=f"item_price_{i}")
            if name:
                items.append({"name": name, "qty": qty, "price": price, "total": qty * price})

        if items:
            subtotal = sum(i["total"] for i in items)
            tax_amount = subtotal * (tax_rate / 100)
            grand_total = subtotal + tax_amount
            invoice_text = f"""INVOICE
Vendor: {vendor}
Invoice Number: {invoice_num}
Date: {invoice_date}
Payment Method: {payment_method}
Currency: {currency}

ITEMS:
"""
            for item in items:
                invoice_text += f"- {item['name']} x{item['qty']} @ {currency} {item['price']:.2f} = {currency} {item['total']:.2f}\n"

            invoice_text += f"""
Subtotal: {currency} {subtotal:.2f}
Tax ({tax_rate}%): {currency} {tax_amount:.2f}
GRAND TOTAL: {currency} {grand_total:.2f}"""

            st.markdown("**Invoice Preview:**")
            st.code(invoice_text, language="text")

    # ════════════════════════════════════════
    # OPTIONS
    # ════════════════════════════════════════
    if invoice_text.strip():
        st.markdown("---")
        st.markdown("**Output Options:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            export_excel = st.checkbox("📊 Export to Excel", value=True)
        with col2:
            export_pdf = st.checkbox("📄 Export Summary PDF", value=False)
        with col3:
            show_preview = st.checkbox("👁️ Show data preview", value=True)

        # ── Scan Button ──
        if st.button("🧾 Scan & Extract Invoice Data"):
            with st.spinner("AI is reading and extracting invoice data..."):
                extracted_csv = ask_groq(
                    f"""Extract ALL invoice/receipt data from the text below and return it as clean CSV.

Rules:
- First row must be headers
- Each line item gets its own row
- Include these columns where available:
  Vendor, Invoice_Number, Date, Item_Name, Quantity, Unit_Price, Total_Price, Subtotal, Tax_Amount, Grand_Total, Currency, Payment_Method, Notes
- If a field is not found, leave it empty
- Output ONLY raw CSV data, no explanations, no markdown

Invoice Text:
{invoice_text}""",
                    system="You are an invoice data extraction expert. Extract all financial data precisely and return only clean CSV format."
                )

            if extracted_csv:
                st.success("✅ Invoice data extracted successfully!")

                # ── Preview ──
                if show_preview:
                    try:
                        from io import StringIO
                        df_preview = pd.read_csv(StringIO(extracted_csv))
                        st.markdown("**📊 Extracted Data Preview:**")
                        st.dataframe(df_preview, use_container_width=True)

                        # Quick stats
                        st.markdown("**📈 Quick Summary:**")
                        qcol1, qcol2, qcol3 = st.columns(3)
                        with qcol1:
                            if "Grand_Total" in df_preview.columns:
                                try:
                                    total = pd.to_numeric(
                                        df_preview["Grand_Total"].dropna(),
                                        errors="coerce"
                                    ).max()
                                    st.metric("Grand Total", f"{total:,.2f}" if pd.notna(total) else "—")
                                except:
                                    st.metric("Grand Total", "—")
                        with qcol2:
                            if "Item_Name" in df_preview.columns:
                                items_count = df_preview["Item_Name"].dropna().nunique()
                                st.metric("Unique Items", items_count)
                        with qcol3:
                            if "Vendor" in df_preview.columns:
                                vendor_name = df_preview["Vendor"].dropna().iloc[0] if not df_preview["Vendor"].dropna().empty else "—"
                                st.metric("Vendor", str(vendor_name)[:20])

                    except Exception as e:
                        st.code(extracted_csv, language="text")

                # ── Excel Export ──
                if export_excel:
                    excel_bytes = csv_text_to_excel(extracted_csv)
                    if excel_bytes:
                        st.download_button(
                            label="⬇ Download Excel Spreadsheet",
                            data=excel_bytes,
                            file_name="ernad_invoice_data.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )

                # ── PDF Export ──
                if export_pdf:
                    summary_text = ask_groq(
                        f"""Create a clean, professional invoice summary report from this data:

{extracted_csv}

Format it clearly with all key details, totals, and a professional layout.""",
                        system="You are a professional invoice report writer. Create clean, well-formatted invoice summaries."
                    )
                    pdf_bytes = text_to_pdf(
                        summary_text,
                        title="Invoice Summary — ErnAd DocuMind AI"
                    )
                    st.download_button(
                        label="⬇ Download Invoice Summary PDF",
                        data=pdf_bytes,
                        file_name="ernad_invoice_summary.pdf",
                        mime="application/pdf"
                    )

                # ── Raw CSV ──
                with st.expander("View Raw CSV Data"):
                    st.code(extracted_csv, language="text")

            else:
                st.error("Could not extract data. Please check your invoice and try again.")