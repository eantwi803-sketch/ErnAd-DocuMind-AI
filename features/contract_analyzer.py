import streamlit as st
from utils.ai_helper import ask_groq
from utils.pdf_utils import read_pdf_text, text_to_pdf
from utils.word_utils import read_word

def render():
    st.markdown("<div class='section-header'>⚖️ Contract Analyzer</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload any contract — AI reads it and flags every risky clause, missing protection, and unfair term</div>", unsafe_allow_html=True)

    # ── Warning Banner ──
    st.markdown("""
        <div style='background: #1a1000; border: 1px solid #554400; border-radius: 10px;
                    padding: 12px 16px; margin-bottom: 20px;'>
            <span style='color: #ffaa00; font-size: 13px;'>
                ⚠️ <strong>Disclaimer:</strong> ErnAd DocuMind AI is not a law firm.
                This analysis is for informational purposes only and does not constitute
                legal advice. Always consult a qualified lawyer before signing any contract.
            </span>
        </div>
    """, unsafe_allow_html=True)

    # ── Input Method ──
    input_method = st.radio(
        "How do you want to provide the contract?",
        ["📂 Upload PDF", "📂 Upload Word (.docx)", "📝 Paste Contract Text"],
        horizontal=True
    )

    contract_text = ""

    if input_method == "📂 Upload PDF":
        pdf_file = st.file_uploader("Upload Contract PDF", type=["pdf"])
        if pdf_file:
            with st.spinner("Reading contract..."):
                contract_text = read_pdf_text(pdf_file)
                if contract_text.strip():
                    st.success(f"✅ Contract loaded — {len(contract_text.split())} words detected")
                else:
                    st.error("Could not extract text from this PDF.")

    elif input_method == "📂 Upload Word (.docx)":
        word_file = st.file_uploader("Upload Contract Word File", type=["docx"])
        if word_file:
            with st.spinner("Reading contract..."):
                contract_text = read_word(word_file)
                if contract_text.strip():
                    st.success(f"✅ Contract loaded — {len(contract_text.split())} words detected")
                else:
                    st.error("Could not read this Word file.")

    else:
        contract_text = st.text_area(
            "Paste your contract text here",
            height=250,
            placeholder="Paste the full contract text here..."
        )

    if contract_text.strip():
        st.markdown("---")

        # ── Analysis Options ──
        st.markdown("**Choose what to analyze:**")
        col1, col2 = st.columns(2)
        with col1:
            check_risks = st.checkbox("🔴 Flag risky clauses", value=True)
            check_missing = st.checkbox("🛡️ Find missing protections", value=True)
            check_score = st.checkbox("📊 Fairness score out of 100", value=True)
        with col2:
            check_summary = st.checkbox("📋 Plain English summary", value=True)
            check_rewrite = st.checkbox("✏️ Suggest rewrites for risky sections", value=False)
            check_export = st.checkbox("📄 Export full report as PDF", value=False)

        contract_type = st.selectbox(
            "What type of contract is this?",
            [
                "General Contract",
                "Employment Contract",
                "Service Agreement",
                "Non-Disclosure Agreement (NDA)",
                "Lease / Rental Agreement",
                "Sales Contract",
                "Partnership Agreement",
                "Freelance / Contractor Agreement",
                "Loan Agreement",
            ]
        )

        # ── Analyze Button ──
        if st.button("⚖️ Analyze Contract Now"):
            full_report = f"ErnAd DocuMind AI — Contract Analysis Report\n{'='*55}\nContract Type: {contract_type}\n\n"

            # ════════════════════════════════════════
            # PLAIN ENGLISH SUMMARY
            # ════════════════════════════════════════
            if check_summary:
                with st.spinner("📋 Generating plain English summary..."):
                    summary = ask_groq(
                        f"""Summarize this {contract_type} in plain simple English.
Cover: what it is about, who the parties are, key obligations,
duration, payment terms if any, and termination conditions.

Contract:
{contract_text[:6000]}""",
                        system="You are a legal document expert. Summarize contracts clearly in plain English that anyone can understand. Be concise but complete."
                    )

                st.markdown("### 📋 Plain English Summary")
                st.info(summary)
                full_report += f"PLAIN ENGLISH SUMMARY\n{'='*55}\n{summary}\n\n"

            # ════════════════════════════════════════
            # FAIRNESS SCORE
            # ════════════════════════════════════════
            if check_score:
                with st.spinner("📊 Calculating fairness score..."):
                    score_response = ask_groq(
                        f"""Analyze this {contract_type} and give it a fairness score out of 100.

Consider:
- Balance of obligations between parties
- Clarity of terms
- Presence of standard protections
- One-sided clauses
- Risky or unusual terms

Contract:
{contract_text[:6000]}

Respond in this exact format:
SCORE: [number]/100
RATING: [Poor / Fair / Good / Excellent]
REASON: [2-3 sentence explanation]""",
                        system="You are a contract fairness evaluator. Be objective and precise."
                    )

                lines = score_response.strip().split("\n")
                score_num = 50
                rating = "Fair"
                reason = score_response

                for line in lines:
                    if line.startswith("SCORE:"):
                        try:
                            score_num = int(line.replace("SCORE:", "").replace("/100", "").strip())
                        except:
                            pass
                    elif line.startswith("RATING:"):
                        rating = line.replace("RATING:", "").strip()
                    elif line.startswith("REASON:"):
                        reason = line.replace("REASON:", "").strip()

                score_color = (
                    "#ff4444" if score_num < 40 else
                    "#ffaa00" if score_num < 70 else
                    "#c8f560"
                )

                st.markdown("### 📊 Fairness Score")
                st.markdown(f"""
                    <div style='background: #111; border: 1px solid #222;
                                border-radius: 14px; padding: 24px; text-align: center;'>
                        <div style='font-size: 56px; font-weight: 800; color: {score_color};'>
                            {score_num}<span style='font-size: 24px; color: #666;'>/100</span>
                        </div>
                        <div style='font-size: 18px; font-weight: 700;
                                    color: {score_color}; margin: 8px 0;'>{rating}</div>
                        <div style='font-size: 13px; color: #888;'>{reason}</div>
                    </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)
                full_report += f"FAIRNESS SCORE\n{'='*55}\n{score_num}/100 — {rating}\n{reason}\n\n"

            # ════════════════════════════════════════
            # RISKY CLAUSES
            # ════════════════════════════════════════
            if check_risks:
                with st.spinner("🔴 Scanning for risky clauses..."):
                    risks = ask_groq(
                        f"""Carefully analyze this {contract_type} and identify ALL risky,
unfair, or problematic clauses.

For each risk found, use this exact format:
🔴 HIGH RISK — [clause name]
Clause: [quote or describe the problematic text]
Why it's risky: [clear explanation]
---
🟡 MEDIUM RISK — [clause name]
Clause: [quote or describe the problematic text]
Why it's risky: [clear explanation]
---

If no risks found in a category, say "None found."

Contract:
{contract_text[:6000]}""",
                        system="You are a contract risk analyst. Be thorough, specific, and clear. Always err on the side of caution."
                    )

                st.markdown("### 🔴 Risky Clauses Found")
                st.markdown(f"""
                    <div style='background: #1a0000; border: 1px solid #440000;
                                border-radius: 12px; padding: 20px;
                                white-space: pre-wrap; font-size: 13px; color: #e0e0e0;
                                line-height: 1.7;'>
                        {risks}
                    </div>
                """, unsafe_allow_html=True)
                full_report += f"RISKY CLAUSES\n{'='*55}\n{risks}\n\n"

            # ════════════════════════════════════════
            # MISSING PROTECTIONS
            # ════════════════════════════════════════
            if check_missing:
                with st.spinner("🛡️ Checking for missing protections..."):
                    missing = ask_groq(
                        f"""Review this {contract_type} and identify important standard
protections, clauses, or terms that are MISSING.

Format each as:
🛡️ MISSING: [protection name]
Why you need it: [clear explanation]
Standard wording: [brief example of what it should say]
---

Contract:
{contract_text[:6000]}""",
                        system="You are a contract protection specialist. Identify gaps and missing standard clauses that protect the reader."
                    )

                st.markdown("### 🛡️ Missing Protections")
                st.markdown(f"""
                    <div style='background: #001a1a; border: 1px solid #004444;
                                border-radius: 12px; padding: 20px;
                                white-space: pre-wrap; font-size: 13px; color: #e0e0e0;
                                line-height: 1.7;'>
                        {missing}
                    </div>
                """, unsafe_allow_html=True)
                full_report += f"MISSING PROTECTIONS\n{'='*55}\n{missing}\n\n"

            # ════════════════════════════════════════
            # SUGGESTED REWRITES
            # ════════════════════════════════════════
            if check_rewrite:
                with st.spinner("✏️ Generating suggested rewrites..."):
                    rewrites = ask_groq(
                        f"""For the most problematic clauses in this {contract_type},
suggest improved, fairer rewritten versions.

Format each as:
✏️ REWRITE: [clause name]
ORIGINAL: [original problematic text]
SUGGESTED: [your improved version]
WHY BETTER: [brief explanation]
---

Contract:
{contract_text[:6000]}""",
                        system="You are a contract drafting expert. Rewrite problematic clauses to be fair, clear, and protective."
                    )

                st.markdown("### ✏️ Suggested Rewrites")
                st.markdown(f"""
                    <div style='background: #001a00; border: 1px solid #004400;
                                border-radius: 12px; padding: 20px;
                                white-space: pre-wrap; font-size: 13px; color: #e0e0e0;
                                line-height: 1.7;'>
                        {rewrites}
                    </div>
                """, unsafe_allow_html=True)
                full_report += f"SUGGESTED REWRITES\n{'='*55}\n{rewrites}\n\n"

            # ════════════════════════════════════════
            # EXPORT PDF REPORT
            # ════════════════════════════════════════
            if check_export:
                st.markdown("---")
                pdf_bytes = text_to_pdf(
                    full_report,
                    title="Contract Analysis Report — ErnAd DocuMind AI"
                )
                st.download_button(
                    label="⬇ Download Full Contract Analysis Report (PDF)",
                    data=pdf_bytes,
                    file_name="ernad_contract_analysis.pdf",
                    mime="application/pdf"
                )

            st.markdown("---")
            st.markdown("""
                <div style='text-align: center; font-size: 11px; color: #444;'>
                    ⚖️ ErnAd DocuMind AI Contract Analyzer —
                    For informational purposes only. Not legal advice.
                </div>
            """, unsafe_allow_html=True)