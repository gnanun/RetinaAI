import sqlite3
import textwrap
from datetime import date
from html import escape

import streamlit as st

from utils.patient_manager import (
    build_patient_export,
    delete_patient,
    get_patient_history,
    register_patient,
    search_patients,
)
from utils.navigation import render_top_navigation


def _mark_patient_export_downloaded(patient_id: str, fingerprint: str) -> None:
    downloaded = st.session_state.get("downloaded_patient_exports", {})
    st.session_state["downloaded_patient_exports"] = {
        **downloaded,
        patient_id: fingerprint,
    }


st.set_page_config(
    page_title="RetinaAI | Patients",
    page_icon=":material/groups:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp { background: #f6f9fc; }
    .block-container { width: 100% !important; max-width: none !important; padding-top: 1rem; }
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"] { display: none !important; }
    .patient-header {
      background: linear-gradient(120deg, #15345b, #0ea5e9);
      color: white; border-radius: 20px; padding: 1.5rem 2rem;
      margin-bottom: 1.2rem;
    }
    .patient-header h1, .patient-header p { color: white !important; }
    .patient-card {
      background: white; border: 1px solid #e2e8f0;
      border-radius: 16px; padding: 1.1rem;
    }
    .stButton > button { border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)

render_top_navigation("Patients")

st.markdown(
    """
    <div class="patient-header">
      <h1>Patient Management</h1>
      <p>Register patients, manage consent, and review associated screening history.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_register, tab_search = st.tabs(["Register patient", "Search patients"])

with tab_register:
    with st.form("patient_registration", clear_on_submit=True):
        st.subheader("Required patient details")
        full_name = st.text_input("Full name")
        dob = st.date_input("Date of birth", value=None, min_value=date(1900, 1, 1))
        age = st.number_input("Age (if date of birth is unavailable)", min_value=0, max_value=130, value=0)

        col1, col2 = st.columns(2)
        with col1:
            gender = st.selectbox("Gender", ["", "Female", "Male", "Intersex", "Prefer not to say", "Other"])
            contact_number = st.text_input("Contact number")
            diabetes_type = st.selectbox("Diabetes type", ["", "Type 1", "Type 2", "Gestational", "Unknown"])
        with col2:
            email = st.text_input("Email")
            address = st.text_area("Address", height=80)
            diabetes_duration = st.text_input("Diabetes duration")

        medical_history = st.text_area("Relevant medical history")
        eye_history = st.text_area("Relevant eye history")

        st.subheader("Informed consent")
        consent_image = st.checkbox("I consent to image processing for diabetic retinopathy screening.")
        consent_storage = st.checkbox("I consent to secure storage of this patient record and screening data.")
        allow_duplicate = st.checkbox("Create this record anyway after checking the duplicate warning.")

        submitted = st.form_submit_button("Register patient", type="primary")

    if submitted:
        try:
            patient = register_patient(
                full_name,
                date_of_birth=dob if dob else None,
                age_years=age if age > 0 else None,
                gender=gender,
                contact_number=contact_number,
                email=email,
                address=address,
                diabetes_type=diabetes_type,
                diabetes_duration=diabetes_duration,
                medical_history=medical_history,
                eye_history=eye_history,
                consent_image_processing=consent_image,
                consent_data_storage=consent_storage,
                allow_duplicate=allow_duplicate,
            )
            st.success(f"Patient registered: {patient['patient_id']}")
        except (ValueError, KeyError) as error:
            st.error(str(error))

with tab_search:
    query = st.text_input("Search by patient ID, name, phone, or email")
    patients = search_patients(query)
    if not patients:
        st.info("No patient records found.")
    for patient in patients:
        with st.expander(
            f"{patient['patient_id']} · {patient['full_name']} "
            f"· {patient.get('date_of_birth') or 'Age ' + str(patient.get('age_years') or '-')}"
        ):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write("**Gender:**", patient.get("gender") or "Not recorded")
                st.write("**Contact:**", patient.get("contact_number") or "Not recorded")
                st.write("**Email:**", patient.get("email") or "Not recorded")
            with col2:
                st.write("**Diabetes:**", patient.get("diabetes_type") or "Not recorded")
                st.write("**Duration:**", patient.get("diabetes_duration") or "Not recorded")
                st.write("**Consent:**",
                         "Recorded" if patient["consent_image_processing"] and patient["consent_data_storage"]
                         else "Incomplete")
            with col3:
                st.write("**Address:**", patient.get("address") or "Not recorded")
                st.write("**Medical history:**", patient.get("medical_history") or "Not recorded")
                st.write("**Eye history:**", patient.get("eye_history") or "Not recorded")

            try:
                history = get_patient_history(patient["patient_id"])
            except KeyError:
                history = {
                    "screenings": [],
                    "referrals": [],
                    "followups": [],
                    "clinician_reviews": [],
                }
            st.caption(
                f"Screenings: {len(history['screenings'])} · "
                f"Referrals: {len(history['referrals'])} · "
                f"Follow-ups: {len(history['followups'])} · "
                f"Clinician reviews: {len(history['clinician_reviews'])}"
            )

            try:
                export_data, missing_reports, export_fingerprint = build_patient_export(
                    patient["patient_id"]
                )
            except (KeyError, OSError, ValueError, RuntimeError, sqlite3.Error) as error:
                st.error(f"Could not prepare the patient export: {error}")
                continue

            st.download_button(
                "Download patient record and history (.zip)",
                data=export_data,
                file_name=f"{patient['patient_id']}_patient_history.zip",
                mime="application/zip",
                key=f"download_patient_export_{patient['patient_id']}",
                on_click=_mark_patient_export_downloaded,
                args=(patient["patient_id"], export_fingerprint),
            )
            if missing_reports:
                st.warning(
                    "Some saved screening PDFs were unavailable and were not "
                    "included: " + ", ".join(missing_reports)
                )

            previous_exports = st.session_state.get("downloaded_patient_exports", {})
            downloaded = previous_exports.get(patient["patient_id"]) == export_fingerprint
            if patient["patient_id"] in previous_exports and not downloaded:
                st.warning("Patient data changed. Download the latest export before deletion.")
            confirmed = st.checkbox(
                "I have downloaded this export and understand deletion is permanent.",
                key=f"confirm_patient_delete_{patient['patient_id']}",
                disabled=not downloaded,
            )
            if st.button(
                "Delete patient and all associated history",
                key=f"delete_patient_{patient['patient_id']}",
                type="secondary",
                disabled=not downloaded or not confirmed,
            ):
                try:
                    delete_patient(patient["patient_id"])
                except RuntimeError as error:
                    st.error(f"Deletion completed with a cleanup issue: {error}")
                except (KeyError, OSError, ValueError, sqlite3.Error) as error:
                    st.error(f"Patient deletion did not complete: {error}")
                else:
                    previous_exports.pop(patient["patient_id"], None)
                    st.session_state["downloaded_patient_exports"] = previous_exports
                    st.success("Patient and associated history deleted.")
                    st.rerun()
