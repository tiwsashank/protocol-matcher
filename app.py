import streamlit as st
import plotly.graph_objects as go
import json
from week2_extractor import extract_eligibility_criteria
from week2_matcher import match_patient_to_trial
from week2_parser import get_patient_profile
from week3_batch import batch_match

st.set_page_config(page_title="Protocol Matcher", layout="wide")
st.title("🧬 Protocol-to-Patient Matcher")
st.caption("AI-Powered Oncology Clinical Trial Eligibility Screening")

tab1, tab2 = st.tabs(["Single Patient", "Batch Screening"])

# ── TAB 1: Single Patient ──
with tab1:
    with st.sidebar:
        st.header("Run Matching")
        uploaded_pdf = st.file_uploader("Upload Trial Protocol (PDF or JSON)", type=["pdf", "json"])
        patient_id = st.text_input("Patient ID (e.g. P007)")
        run_btn = st.button("Run Match", type="primary")

    if run_btn and uploaded_pdf and patient_id:
        filename = uploaded_pdf.name
        ext = filename.split('.')[-1]
        save_path = f"protocols/temp_trial.{ext}"
        with open(save_path, "wb") as f:
            f.write(uploaded_pdf.read())

        with st.spinner("Extracting eligibility criteria..."):
            criteria = extract_eligibility_criteria(save_path)

        with st.spinner(f"Matching patient {patient_id}..."):
            profile = get_patient_profile(patient_id, 'data/breast_cancer_patients.csv')
            match = match_patient_to_trial(profile, criteria)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Patient Profile")
            st.json(profile)

        with col2:
            st.subheader("Match Result")

            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=match["match_score"],
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "darkblue"},
                    "steps": [
                        {"range": [0, 40], "color": "red"},
                        {"range": [40, 70], "color": "orange"},
                        {"range": [70, 100], "color": "green"},
                    ]
                },
                title={"text": "Match Score"}
            ))
            fig.update_layout(height=250, margin=dict(t=40, b=0))
            st.plotly_chart(fig, use_container_width=True)

            verdict = match["verdict"]
            if verdict == "ELIGIBLE":
                st.success(f"✅ {verdict}")
            elif verdict == "NOT ELIGIBLE":
                st.error(f"❌ {verdict}")
            else:
                st.warning(f"⚠️ {verdict}")

            conf = match["confidence"]
            if conf == "HIGH":
                st.success(f"Confidence: {conf}")
            elif conf == "MEDIUM":
                st.info(f"Confidence: {conf}")
            else:
                st.warning(f"Confidence: {conf} — manual review required")

            st.markdown(f"**Reasoning:** {match['reasoning']}")

        st.subheader("Criteria Breakdown")

        if match.get("inclusion_met"):
            st.markdown("**Inclusion Met**")
            for c in match["inclusion_met"]:
                st.markdown(f"✅ {c}")

        if match.get("inclusion_failed"):
            st.markdown("**Inclusion Failed**")
            for c in match["inclusion_failed"]:
                st.markdown(f"❌ {c}")

        if match.get("inclusion_unknown"):
            st.markdown("**Unknown / Missing Data**")
            for c in match["inclusion_unknown"]:
                st.markdown(f"⚠️ {c}")

        if match.get("exclusion_triggered"):
            st.markdown("**Exclusion Criteria Triggered**")
            for c in match["exclusion_triggered"]:
                st.markdown(f"🚫 {c}")

    elif run_btn:
        st.warning("Please upload a PDF and enter a Patient ID.")

# ── TAB 2: Batch Screening ──
with tab2:
    st.subheader("Batch Patient Screening")
    st.caption("Match multiple patients against one trial protocol")

    batch_protocol = st.file_uploader("Upload Trial Protocol (PDF or JSON)", type=["pdf", "json"], key="batch_upload")
    num_patients = st.slider("Number of patients to screen", 5, 50, 10)

    if st.button("Run Batch Screening", type="primary"):
        if batch_protocol:
            filename = batch_protocol.name
            ext = filename.split('.')[-1]
            save_path = f"protocols/temp_batch.{ext}"
            with open(save_path, "wb") as f:
                f.write(batch_protocol.read())

            with st.spinner(f"Screening {num_patients} patients... this may take a few minutes"):
                results = batch_match(save_path, max_patients=num_patients)

            # Summary stats
            eligible = len(results[results['verdict'] == 'ELIGIBLE'])
            review = len(results[results['verdict'] == 'REVIEW NEEDED'])
            not_eligible = len(results[results['verdict'] == 'NOT ELIGIBLE'])

            col1, col2, col3 = st.columns(3)
            col1.metric("✅ Eligible", eligible)
            col2.metric("⚠️ Review Needed", review)
            col3.metric("❌ Not Eligible", not_eligible)

            st.dataframe(results, use_container_width=True)

            csv = results.to_csv(index=False)
            st.download_button("📥 Download Results CSV", csv, "screening_results.csv")
        else:
            st.warning("Please upload a trial protocol first.")