
import os
import streamlit as st
import pandas as pd
import cv2

from streamlit_folium import st_folium

from modules.image_upload import save_uploaded_image
from modules.quality_check import check_image_quality
from modules.preprocessing import preprocess_image
from modules.detection import detect_oil_spill
from modules.false_detection import review_candidates
from modules.area_estimation import estimate_area
from modules.severity import analyze_severity
from modules.mapping import create_spill_map
from modules.alerts import generate_alert
from modules.reports import generate_report
from modules.history import create_database, save_analysis, get_history


# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Oil Spill Detection System",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 Oil Spill Detection & Monitoring System")

st.write(
    "A software-based system for preliminary screening "
    "of potential oil spill candidates using satellite images."
)

st.warning(
    "Important: This system identifies potential candidates only. "
    "It does not confirm actual oil spills."
)

create_database()


# -------------------------------------------------
# SESSION STATE INITIALIZATION
# -------------------------------------------------

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "map_coordinates" not in st.session_state:
    st.session_state.map_coordinates = None

if "report_data" not in st.session_state:
    st.session_state.report_data = None

if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None


# -------------------------------------------------
# IMAGE UPLOAD
# -------------------------------------------------

st.header("1. Upload Satellite Image")

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["png", "jpg", "jpeg", "tif", "tiff"]
)

if uploaded_file is not None:

    st.image(
        uploaded_file,
        caption="Uploaded Satellite Image",
        use_container_width=True
    )

    if st.button("Analyze Image", type="primary"):

        try:
            with st.spinner("Analyzing image..."):

                # Save uploaded image
                file_path = save_uploaded_image(uploaded_file)

                # Image quality check
                is_valid, quality_message = check_image_quality(
                    file_path
                )

                if not is_valid:
                    st.error(quality_message)
                    st.stop()

                # Preprocessing
                processed_data = preprocess_image(file_path)
                processed_image = processed_data["image"]

                # Detection
                detection_result = detect_oil_spill(
                    processed_image
                )

                candidates = detection_result["candidates"]

                # False detection review
                reviewed_candidates = review_candidates(
                    candidates,
                    processed_image.shape
                )

                # Area estimation
                area_result = estimate_area(
                    detection_result["mask"]
                )

                # Preliminary screening priority
                severity_result = analyze_severity(
                    candidates,
                    processed_image.shape
                )

                # Alert generation
                alert_result = generate_alert(
                    severity_result["priority"],
                    area_result["coverage_percentage"],
                    detection_result["candidate_count"]
                )

                # Save analysis history
                save_analysis(
                    uploaded_file.name,
                    detection_result["candidate_count"],
                    processed_data["width"],
                    processed_data["height"],
                    severity_result["priority"]
                )

                # Report information
                report_data = {
                    "Image Name": uploaded_file.name,
                    "Image Width": processed_data["width"],
                    "Image Height": processed_data["height"],
                    "Candidate Count": detection_result["candidate_count"],
                    "Screening Priority": severity_result["priority"],
                    "Candidate Pixel Area": area_result["candidate_pixel_area"],
                    "Candidate Coverage Percentage":
                        area_result["coverage_percentage"],
                    "Area Unit": area_result["area_unit"],
                    "Detection Method": detection_result["method"],
                    "Verification Status": "Pending Verification",
                    "Alert Message": alert_result["message"],
                    "Important Note":
                        "Potential candidates only; not confirmed oil spills."
                }

                # Store results in session state
                st.session_state.analysis_result = {
                    "processed_image": processed_image,
                    "mask": detection_result["mask"],
                    "candidates": reviewed_candidates,
                    "detection": detection_result,
                    "area": area_result,
                    "severity": severity_result,
                    "alert": alert_result
                }

                st.session_state.report_data = report_data
                st.session_state.pdf_path = None

                st.success("Image analysis completed successfully!")

        except Exception as error:
            st.error(f"Analysis Error: {error}")


# -------------------------------------------------
# DISPLAY ANALYSIS RESULTS
# -------------------------------------------------

if st.session_state.analysis_result is not None:

    result = st.session_state.analysis_result

    st.divider()
    st.header("2. Image Processing Results")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Preprocessed Image")
        st.image(
            result["processed_image"],
            caption="Processed Grayscale Image",
            use_container_width=True
        )

    with col2:
        st.subheader("Candidate Detection Mask")
        st.image(
            result["mask"],
            caption="Potential Candidate Regions",
            use_container_width=True
        )

    # Candidate count
    st.divider()
    st.header("3. Candidate Detection")

    st.metric(
        "Potential Candidate Count",
        result["detection"]["candidate_count"]
    )

    st.write("Detection Method:", result["detection"]["method"])

    st.info(result["detection"]["note"])

    if result["candidates"]:

        candidate_table = pd.DataFrame(result["candidates"])

        st.subheader("Candidate Review Table")
        st.dataframe(
            candidate_table,
            use_container_width=True
        )

    else:
        st.info("No potential candidate regions were detected.")

    # Area estimation
    st.divider()
    st.header("4. Candidate Area Estimation")

    area = result["area"]

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Candidate Pixels",
            area["candidate_pixel_area"]
        )

    with col2:
        st.metric(
            "Candidate Coverage",
            f'{area["coverage_percentage"]}%'
        )

    st.caption(area["note"])

    # Screening priority
    st.divider()
    st.header("5. Preliminary Screening Priority")

    severity = result["severity"]

    st.subheader(
        f'Priority: {severity["priority"]}'
    )

    st.write(severity["message"])

    # Alert
    st.divider()
    st.header("6. Alert Information")

    alert = result["alert"]

    st.write("Alert ID:", alert["alert_id"])
    st.write("Date:", alert["date"])
    st.write("Priority:", alert["screening_priority"])
    st.write("Candidate Count:", alert["candidate_count"])
    st.write("Verification:", alert["verification_status"])

    st.info(alert["message"])
    st.caption(alert["note"])


# -------------------------------------------------
# MANUAL COORDINATES AND CANDIDATE MAP
# -------------------------------------------------

st.divider()
st.header("7. Candidate Location Map")

st.write(
    "Enter the latitude and longitude manually to display "
    "a location marker on the map."
)

with st.form("candidate_map_form"):

    latitude = st.number_input(
        "Latitude",
        min_value=-90.0,
        max_value=90.0,
        value=13.0827,
        format="%.6f"
    )

    longitude = st.number_input(
        "Longitude",
        min_value=-180.0,
        max_value=180.0,
        value=80.2707,
        format="%.6f"
    )

    display_map = st.form_submit_button(
        "Display Candidate Map"
    )

    if display_map:
        st.session_state.map_coordinates = (
            latitude,
            longitude
        )


# Display map outside the form.
# This keeps the map visible after Streamlit reruns.

if st.session_state.map_coordinates is not None:

    map_latitude, map_longitude = (
        st.session_state.map_coordinates
    )

    map_priority = "Unknown"

    if st.session_state.analysis_result is not None:
        map_priority = (
            st.session_state.analysis_result["severity"]["priority"]
        )

    st.subheader("Candidate Location Map")

    st.caption(
        "Location entered manually. "
        "This location is not automatically extracted from the image."
    )

    candidate_map = create_spill_map(
        map_latitude,
        map_longitude,
        map_priority
    )

    st_folium(
        candidate_map,
        width=None,
        height=450,
        key="candidate_location_map"
    )


# -------------------------------------------------
# PDF REPORT
# -------------------------------------------------

st.divider()
st.header("8. Generate PDF Report")

if st.session_state.report_data is not None:

    if st.button("Generate PDF Report"):

        try:
            pdf_path = generate_report(
                st.session_state.report_data
            )

            st.session_state.pdf_path = pdf_path

            st.success("PDF report generated successfully!")

        except Exception as error:
            st.error(f"Report Error: {error}")

    if (
        st.session_state.pdf_path is not None
        and os.path.exists(st.session_state.pdf_path)
    ):

        with open(st.session_state.pdf_path, "rb") as pdf_file:

            st.download_button(
                label="Download PDF Report",
                data=pdf_file.read(),
                file_name=os.path.basename(
                    st.session_state.pdf_path
                ),
                mime="application/pdf"
            )

else:
    st.info("Analyze an image first to generate a PDF report.")


# -------------------------------------------------
# ANALYSIS HISTORY
# -------------------------------------------------

st.divider()
st.header("9. Analysis History")

history_records = get_history()

if history_records:

    history_columns = [
        "ID",
        "Analysis Date",
        "Image Name",
        "Candidate Count",
        "Image Width",
        "Image Height",
        "Status"
    ]

    history_dataframe = pd.DataFrame(
        history_records,
        columns=history_columns
    )

    st.dataframe(
        history_dataframe,
        use_container_width=True
    )

else:
    st.info("No analysis history available yet.")


# -------------------------------------------------
# FOOTER
# -------------------------------------------------

st.divider()

st.caption(
    "Oil Spill Detection & Monitoring System | "
    "Academic Project | Preliminary Screening Prototype"
)
