
import os
import html
import streamlit as st
import pandas as pd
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


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="Oil Spill Detection System",
    page_icon="🌊",
    layout="wide"
)


# ---------------------------------------------------------
# CUSTOM CSS - DARK THEME AND CLEAR TEXT
# ---------------------------------------------------------

st.markdown("""
<style>

/* Main application background */
.stApp {
    background: linear-gradient(135deg, #061426 0%, #102b49 55%, #071b32 100%);
    color: #F4F8FF !important;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* General text */
.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp li,
.stApp small,
.stApp div {
    color: #F1F6FF;
}

/* Headings */
h1, h2, h3, h4, h5 {
    color: #FFFFFF !important;
    font-weight: 750 !important;
}

/* Main title */
h1 {
    color: #65E6DC !important;
}

/* Section headings */
h2, h3 {
    color: #EAF7FF !important;
}

/* Horizontal divider */
hr {
    border-color: #39718D !important;
    margin-top: 2rem;
    margin-bottom: 2rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #091C32 !important;
}

section[data-testid="stSidebar"] * {
    color: #F4F8FF !important;
}

/* Header banner */
.header-card {
    background: linear-gradient(120deg, #123A60, #07566C);
    border: 1px solid #42C9D2;
    border-radius: 18px;
    padding: 25px;
    margin-top: 15px;
    margin-bottom: 30px;
    box-shadow: 0 5px 20px rgba(0,0,0,0.25);
}

.header-card h3 {
    color: #FFFFFF !important;
    margin-top: 0;
}

.header-card p {
    color: #F3FAFF !important;
    font-size: 16px;
    line-height: 1.7;
}

.important-note {
    color: #FFE7A3 !important;
    font-weight: bold;
    margin-top: 12px;
}

/* General information cards */
.info-card {
    background: #163B59;
    border: 1px solid #48BFCB;
    border-radius: 13px;
    padding: 18px;
    margin: 12px 0;
    color: #FFFFFF !important;
}

.info-card p,
.info-card span,
.info-card div {
    color: #FFFFFF !important;
}

/* Success message */
.success-card {
    background: #123F3B;
    border-left: 5px solid #4DE0B4;
    border-radius: 10px;
    padding: 16px;
    margin: 12px 0;
    color: #FFFFFF !important;
}

/* Error message */
.error-card {
    background: #542B36;
    border-left: 5px solid #FF8585;
    border-radius: 10px;
    padding: 16px;
    margin: 12px 0;
    color: #FFFFFF !important;
}

/* Warning message */
.warning-card {
    background: #51421F;
    border-left: 5px solid #FFD166;
    border-radius: 10px;
    padding: 16px;
    margin: 12px 0;
    color: #FFFFFF !important;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #123B60, #174C70);
    border: 1px solid #48BFCB;
    border-radius: 13px;
    padding: 18px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label *,
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #FFFFFF !important;
}

/* File uploader outer area */
div[data-testid="stFileUploader"] {
    background: #102F4F !important;
    border: 2px dashed #4ED5DB !important;
    border-radius: 15px !important;
    padding: 15px !important;
}

/* File uploader all text */
div[data-testid="stFileUploader"] *,
div[data-testid="stFileUploaderDropzone"] * {
    color: #FFFFFF !important;
}

/* File uploader dropzone */
div[data-testid="stFileUploaderDropzone"] {
    background: #173D60 !important;
    border: 1px solid #7ACBD7 !important;
    border-radius: 12px !important;
}

/* File uploader button */
div[data-testid="stFileUploader"] button {
    background: #EAF7FF !important;
    color: #102B45 !important;
    border: 1px solid #FFFFFF !important;
    border-radius: 8px !important;
}

div[data-testid="stFileUploader"] button * {
    color: #102B45 !important;
}

/* Text input and number input */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background: #F4F8FC !important;
    color: #142B40 !important;
    border: 1px solid #7CCAD5 !important;
    border-radius: 8px !important;
}

/* Input labels */
.stTextInput label,
.stNumberInput label,
.stSelectbox label,
.stTextArea label {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* Buttons */
.stButton button,
.stDownloadButton button,
.stFormSubmitButton button {
    background: linear-gradient(90deg, #087E9A, #11A7B5) !important;
    color: #FFFFFF !important;
    border: 1px solid #5DE2E5 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    min-height: 45px;
}

/* Button inner text */
.stButton button *,
.stDownloadButton button *,
.stFormSubmitButton button * {
    color: #FFFFFF !important;
}

/* Button hover */
.stButton button:hover,
.stDownloadButton button:hover,
.stFormSubmitButton button:hover {
    background: #13AFC0 !important;
    border-color: #FFFFFF !important;
}

/* Native alert boxes - force readable dark text */
div[data-testid="stAlert"] {
    background: #EAF4FA !important;
    border: 1px solid #70C8D5 !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] svg {
    color: #102B45 !important;
}

/* Tables */
div[data-testid="stTable"] {
    background: #102B45 !important;
    border: 1px solid #4B9EBA !important;
    border-radius: 10px !important;
    overflow: hidden;
}

div[data-testid="stTable"] table {
    background: #102B45 !important;
    color: #FFFFFF !important;
}

div[data-testid="stTable"] th {
    background: #17617A !important;
    color: #FFFFFF !important;
    font-weight: bold !important;
    text-align: left !important;
}

div[data-testid="stTable"] td {
    background: #163B59 !important;
    color: #FFFFFF !important;
    border-bottom: 1px solid #39718D !important;
}

/* Dataframe fallback */
div[data-testid="stDataFrame"] {
    background: #102B45 !important;
    color: #FFFFFF !important;
}

/* Captions */
.stCaption,
.stCaption p {
    color: #D6E9F5 !important;
}

/* Images */
img {
    border-radius: 10px;
}

/* Expander */
details {
    background: #12324F !important;
    border: 1px solid #397D98 !important;
    border-radius: 10px !important;
}

details summary,
details summary span {
    color: #FFFFFF !important;
}

/* Footer */
.footer-text {
    text-align: center;
    color: #C6D9E8 !important;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def show_success(message):
    st.markdown(
        f'<div class="success-card">{html.escape(str(message))}</div>',
        unsafe_allow_html=True
    )


def show_warning(message):
    st.markdown(
        f'<div class="warning-card">{html.escape(str(message))}</div>',
        unsafe_allow_html=True
    )


def show_error(message):
    st.markdown(
        f'<div class="error-card">{html.escape(str(message))}</div>',
        unsafe_allow_html=True
    )


def show_table(dataframe):
    """Display a table with readable dark-theme colours."""
    styled = (
        dataframe.style
        .set_properties(**{
            "background-color": "#163B59",
            "color": "#FFFFFF",
            "border-color": "#39718D",
            "text-align": "left"
        })
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#17617A"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("border", "1px solid #39718D")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("color", "#FFFFFF"),
                    ("border", "1px solid #39718D")
                ]
            },
            {
                "selector": "table",
                "props": [
                    ("background-color", "#163B59"),
                    ("border-collapse", "collapse"),
                    ("width", "100%")
                ]
            }
        ])
    )
    st.table(styled)


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "map_coordinates" not in st.session_state:
    st.session_state.map_coordinates = None

if "report_data" not in st.session_state:
    st.session_state.report_data = None

if "pdf_path" not in st.session_state:
    st.session_state.pdf_path = None


# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------

create_database()


# ---------------------------------------------------------
# APPLICATION HEADER
# ---------------------------------------------------------

st.title("🌊 Oil Spill Detection & Monitoring System")

st.markdown("""
<div class="header-card">
    <h3>Environmental Monitoring Dashboard</h3>
    <p>
        Upload satellite images, screen potential oil spill candidates,
        review image regions and view manually entered candidate locations.
    </p>
    <p class="important-note">
        Important: Results are preliminary candidates only.
        They do not confirm an actual oil spill.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# 1. IMAGE UPLOAD
# ---------------------------------------------------------

st.header("1. Upload Satellite Image")

st.write(
    "Select a satellite image in PNG, JPG or supported TIFF format."
)

uploaded_file = st.file_uploader(
    "Upload Image",
    type=["png", "jpg", "jpeg", "tif", "tiff"],
    key="satellite_image_uploader"
)

if uploaded_file is not None:
    st.markdown(
        f"""
        <div class="info-card">
            <b>Selected file:</b> {html.escape(uploaded_file.name)}
            <br>
            <b>File size:</b> {uploaded_file.size / (1024 * 1024):.2f} MB
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# ---------------------------------------------------------
# ANALYZE IMAGE
# ---------------------------------------------------------

if st.button("Analyze Image", type="primary", use_container_width=False):

    if uploaded_file is None:
        show_warning("Please upload a satellite image before analysis.")

    else:
        try:
            with st.spinner("Processing image. Please wait..."):

                # Save uploaded image
                image_path = save_uploaded_image(uploaded_file)

                # Image quality check
                quality_ok, quality_message = check_image_quality(image_path)

                if not quality_ok:
                    raise ValueError(quality_message)

                # Preprocessing
                processed_data = preprocess_image(image_path)
                processed_image = processed_data["image"]

                # Candidate detection
                detection_result = detect_oil_spill(processed_image)

                candidates = detection_result["candidates"]
                detection_mask = detection_result["mask"]

                # False detection review
                reviewed_candidates = review_candidates(
                    candidates,
                    processed_image.shape
                )

                # Area estimation
                area_result = estimate_area(detection_mask)

                # Preliminary screening priority
                severity_result = analyze_severity(
                    candidates,
                    processed_image.shape
                )

                # Alert generation
                alert_result = generate_alert(
                    severity_result["priority"],
                    area_result["coverage_percentage"],
                    len(candidates)
                )

                # Save analysis history
                save_analysis(
                    uploaded_file.name,
                    len(candidates),
                    processed_image.shape[1],
                    processed_image.shape[0],
                    "Preliminary candidates"
                )

                # Report information
                report_data = {
                    "Image Name": uploaded_file.name,
                    "Image Width": processed_image.shape[1],
                    "Image Height": processed_image.shape[0],
                    "Image Quality": quality_message,
                    "Detection Method": detection_result["method"],
                    "Potential Candidate Count": len(candidates),
                    "Candidate Pixel Area": area_result["candidate_pixel_area"],
                    "Candidate Coverage Percentage":
                        area_result["coverage_percentage"],
                    "Preliminary Screening Priority":
                        severity_result["priority"],
                    "Alert Status": alert_result["verification_status"],
                    "Alert Message": alert_result["message"],
                    "Verification": "Pending Verification",
                    "Important Note":
                        "Potential candidates only; not confirmed oil spills."
                }

                # Save results in session
                st.session_state.analysis_result = {
                    "processed_image": processed_image,
                    "detection_mask": detection_mask,
                    "detection_result": detection_result,
                    "reviewed_candidates": reviewed_candidates,
                    "area_result": area_result,
                    "severity_result": severity_result,
                    "alert_result": alert_result,
                    "image_name": uploaded_file.name
                }

                st.session_state.report_data = report_data
                st.session_state.pdf_path = None

            show_success("Image analysis completed successfully.")

        except Exception as error:
            show_error(f"Analysis failed: {error}")


# ---------------------------------------------------------
# DISPLAY ANALYSIS RESULTS
# ---------------------------------------------------------

result = st.session_state.analysis_result

if result is not None:

    st.divider()

    # -----------------------------------------------------
    # 2. IMAGE PROCESSING RESULTS
    # -----------------------------------------------------

    st.header("2. Image Processing Results")

    image_column, mask_column = st.columns(2)

    with image_column:
        st.subheader("Preprocessed Image")
        st.image(
            result["processed_image"],
            use_container_width=True,
            clamp=True
        )

    with mask_column:
        st.subheader("Candidate Detection Mask")
        st.image(
            result["detection_mask"],
            use_container_width=True,
            clamp=True
        )

    st.divider()

    # -----------------------------------------------------
    # 3. CANDIDATE DETECTION
    # -----------------------------------------------------

    st.header("3. Candidate Detection")

    detection_result = result["detection_result"]
    reviewed_candidates = result["reviewed_candidates"]

    metric_col1, metric_col2 = st.columns(2)

    with metric_col1:
        st.metric(
            "Potential Candidate Count",
            detection_result["candidate_count"]
        )

    with metric_col2:
        st.metric(
            "Candidates Needing Review",
            sum(
                1 for item in reviewed_candidates
                if item["review_status"] == "Needs Review"
            )
        )

    st.markdown(
        f"""
        <div class="info-card">
            <b>Detection Method:</b>
            {html.escape(detection_result["method"])}
            <br><br>
            <b>Threshold Value:</b>
            {detection_result["threshold_value"]:.2f}
            <br><br>
            <b>Note:</b>
            Potential candidates only. These results are not confirmed oil spills.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Candidate Review Table")

    if reviewed_candidates:

        candidate_dataframe = pd.DataFrame(reviewed_candidates)

        if "review_reasons" in candidate_dataframe.columns:
            candidate_dataframe["review_reasons"] = (
                candidate_dataframe["review_reasons"].apply(
                    lambda reasons: ", ".join(reasons)
                    if reasons else "No review flag"
                )
            )

        show_table(candidate_dataframe.head(100))

        if len(candidate_dataframe) > 100:
            st.caption(
                "Showing the first 100 candidates. "
                "The analysis result contains all detected candidates."
            )

    else:
        show_warning("No potential candidates were identified in this image.")

    st.divider()

    # -----------------------------------------------------
    # 4. AREA ESTIMATION
    # -----------------------------------------------------

    st.header("4. Candidate Area Estimation")

    area_result = result["area_result"]

    area_col1, area_col2 = st.columns(2)

    with area_col1:
        st.metric(
            "Candidate Pixel Area",
            f'{area_result["candidate_pixel_area"]:,} pixels'
        )

    with area_col2:
        st.metric(
            "Candidate Coverage",
            f'{area_result["coverage_percentage"]}%'
        )

    show_warning(
        "This is a pixel-based estimate only. "
        "Geographic area in square metres or hectares cannot be calculated "
        "from an ordinary PNG or JPG image without georeferencing information."
    )

    st.divider()

    # -----------------------------------------------------
    # 5. SCREENING PRIORITY
    # -----------------------------------------------------

    st.header("5. Preliminary Screening Priority")

    severity_result = result["severity_result"]
    priority = severity_result["priority"]

    if priority == "High":
        priority_color = "#FF8585"
    elif priority == "Medium":
        priority_color = "#FFD166"
    else:
        priority_color = "#64E6B8"

    st.markdown(
        f"""
        <div class="info-card">
            <h2 style="color:{priority_color} !important;">
                {html.escape(priority)} Priority
            </h2>
            <p>
                <b>Candidate Coverage:</b>
                {severity_result["coverage_percentage"]}%
            </p>
            <p>
                {html.escape(severity_result["message"])}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # -----------------------------------------------------
    # 6. ALERT INFORMATION
    # -----------------------------------------------------

    st.header("6. Alert Information")

    alert = result["alert_result"]

    st.markdown(
        f"""
        <div class="warning-card">
            <h3 style="color:#FFFFFF !important;">Alert Details</h3>
            <p><b>Alert ID:</b> {html.escape(str(alert["alert_id"]))}</p>
            <p><b>Date:</b> {html.escape(str(alert["date"]))}</p>
            <p><b>Screening Priority:</b>
                {html.escape(str(alert["screening_priority"]))}</p>
            <p><b>Potential Candidate Count:</b>
                {alert["candidate_count"]}</p>
            <p><b>Candidate Coverage:</b>
                {alert["candidate_coverage_percentage"]}%</p>
            <p><b>Verification Status:</b>
                {html.escape(str(alert["verification_status"]))}</p>
            <p><b>Alert Message:</b>
                {html.escape(str(alert["message"]))}</p>
            <p><b>Important:</b>
                {html.escape(str(alert["note"]))}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # -----------------------------------------------------
    # 7. CANDIDATE LOCATION MAP
    # -----------------------------------------------------

    st.header("7. Candidate Location Map")

    st.write(
        "Enter the latitude and longitude manually to display a location marker."
    )

    with st.form("candidate_map_form"):

        map_col1, map_col2 = st.columns(2)

        with map_col1:
            latitude = st.number_input(
                "Latitude",
                min_value=-90.0,
                max_value=90.0,
                value=13.0827,
                format="%.6f"
            )

        with map_col2:
            longitude = st.number_input(
                "Longitude",
                min_value=-180.0,
                max_value=180.0,
                value=80.2707,
                format="%.6f"
            )

        display_map = st.form_submit_button(
            "Display Candidate Map",
            use_container_width=True
        )

        if display_map:
            st.session_state.map_coordinates = (
                latitude,
                longitude
            )

    if st.session_state.map_coordinates is not None:

        map_latitude, map_longitude = st.session_state.map_coordinates

        candidate_map = create_spill_map(
            map_latitude,
            map_longitude,
            severity_result["priority"]
        )

        st_folium(
            candidate_map,
            width=None,
            height=450,
            key="candidate_location_map"
        )

        show_warning(
            "The map marker uses manually entered coordinates. "
            "It is not automatically extracted from the uploaded image "
            "and does not confirm the actual location of a spill."
        )

    st.divider()

    # -----------------------------------------------------
    # 8. GENERATE PDF REPORT
    # -----------------------------------------------------

    st.header("8. Generate PDF Report")

    st.write(
        "Generate a PDF summary of the latest image screening result."
    )

    if st.button("Generate PDF Report", use_container_width=True):

        try:
            pdf_path = generate_report(
                st.session_state.report_data
            )

            st.session_state.pdf_path = pdf_path
            show_success("PDF report generated successfully.")

        except Exception as error:
            show_error(f"PDF generation failed: {error}")

    if (
        st.session_state.pdf_path is not None
        and os.path.exists(st.session_state.pdf_path)
    ):

        with open(st.session_state.pdf_path, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()

        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name=os.path.basename(st.session_state.pdf_path),
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()


# ---------------------------------------------------------
# 9. ANALYSIS HISTORY
# ---------------------------------------------------------

st.header("9. Analysis History")

history_records = get_history()

if history_records:

    history_dataframe = pd.DataFrame(
        history_records,
        columns=[
            "ID",
            "Analysis Date",
            "Image Name",
            "Candidate Count",
            "Image Width",
            "Image Height",
            "Status"
        ]
    )

    show_table(history_dataframe.head(50))

    st.caption("Showing the latest 50 analysis records.")

else:
    show_warning("No analysis history is available yet.")


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown("""
<hr>
<div class="footer-text">
    Oil Spill Detection & Monitoring System
    <br>
    Preliminary Image Screening Prototype
    <br>
    Results require further verification.
</div>
""", unsafe_allow_html=True)
