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


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Oil Spill Detection System",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at 78% 5%, #153c66 0%, #091b31 42%, #061326 100%);
    color: #f4f8ff;
}
.block-container {
    max-width: 1600px;
    padding-top: 1.1rem;
    padding-bottom: 1.2rem;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1c33, #102b49) !important;
    border-right: 1px solid #244b70;
}
[data-testid="stSidebar"] * {
    color: #f4f8ff !important;
}
h1 {
    color: #f7fbff !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}
h2, h3, p, label {
    color: #f2f7ff !important;
}
.brand-box {
    padding: 8px 5px 18px 5px;
    border-bottom: 1px solid #294766;
    margin-bottom: 15px;
}
.brand-icon {
    font-size: 42px;
}
.brand-title {
    font-size: 19px;
    font-weight: 800;
    line-height: 1.25;
    color: white;
    margin-top: 8px;
}
.side-tagline {
    text-align: center;
    color: #d9e8f7;
    font-size: 14px;
    margin-top: 26px;
}
.main-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 13px 18px;
    border-radius: 16px;
    background: linear-gradient(100deg, #102e50, #0b4264, #123b68);
    border: 1px solid #2c8db5;
    margin-bottom: 12px;
}
.main-header .wave {
    font-size: 42px;
}
.main-header .sub {
    color: #cde6fa;
    font-style: italic;
    font-size: 15px;
}
.warning-banner {
    background: #ffd45c;
    color: #332500 !important;
    border-radius: 9px;
    padding: 10px 15px;
    font-weight: 800;
    margin: 8px 0 14px 0;
}
.panel {
    background: linear-gradient(145deg, #152b45, #102239);
    border: 1px solid #294b6e;
    border-radius: 14px;
    padding: 13px 15px;
    min-height: 100%;
}
.panel-title {
    font-size: 17px;
    font-weight: 800;
    color: #f6f9ff;
    margin-bottom: 8px;
}
.step {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 25px;
    height: 25px;
    border-radius: 50%;
    background: #1677e8;
    color: white !important;
    font-weight: 800;
    margin-right: 7px;
}
.upload-panel {
    background: linear-gradient(120deg, #142b46, #10243b);
    border: 1px solid #294b6e;
    border-radius: 14px;
    padding: 12px 16px 8px 16px;
    margin-bottom: 12px;
}
.success-banner {
    background: #12483c;
    border-left: 5px solid #4ce0a8;
    border-radius: 9px;
    padding: 12px 15px;
    color: #eafff5 !important;
    font-weight: 700;
}
.status-warn {
    color: #ffd45c !important;
    font-weight: 800;
}
.small-muted {
    color: #c4d4e8 !important;
    font-size: 13px;
}
div[data-testid="stFileUploader"] {
    background: #172f4b;
    border: 1px solid #416786;
    border-radius: 10px;
    padding: 7px 10px;
}
div[data-testid="stFileUploader"] * {
    color: #f4f8ff !important;
}
div[data-testid="stFileUploaderDropzone"] {
    background: #1b3857;
    border: 1px dashed #6ab9d1;
    border-radius: 9px;
}
div[data-testid="stFileUploader"] button {
    background: #eaf4ff !important;
    color: #17304a !important;
}
.stButton button, .stDownloadButton button {
    border-radius: 9px;
    font-weight: 750;
    min-height: 42px;
    background: linear-gradient(90deg, #0878e8, #145bd0);
    color: #fff !important;
    border: 1px solid #5aa9ff;
}
div[data-testid="stMetric"] {
    background: #193957;
    border: 1px solid #36749b;
    border-radius: 10px;
    padding: 9px 12px;
}
div[data-testid="stMetric"] * {
    color: #fff !important;
}
.stTextInput input, .stNumberInput input {
    background: #f3f7fb !important;
    color: #142b40 !important;
}
div[data-testid="stTable"] {
    border: 1px solid #315675;
    border-radius: 9px;
    overflow: hidden;
}
div[data-testid="stTable"] th {
    background: #1c5276 !important;
    color: #fff !important;
}
div[data-testid="stTable"] td {
    background: #142c46 !important;
    color: #fff !important;
}
details {
    background: #142b45;
    border: 1px solid #315675;
    border-radius: 10px;
    padding: 3px 8px;
}
details summary, details summary * {
    color: #fff !important;
}
.footer {
    text-align: center;
    color: #9fb8d0;
    font-size: 12px;
    padding: 12px 0 0 0;
}
</style>
""", unsafe_allow_html=True)


# HELPER FUNCTIONS
def safe_html(value):
    return html.escape(str(value))


def show_success(message):
    st.markdown(
        f'<div class="success-banner">✓ {safe_html(message)}</div>',
        unsafe_allow_html=True
    )


def show_table(dataframe):
    st.table(dataframe)


def render_history():
    st.markdown("### 📋 Analysis History")

    records = get_history()

    if records:
        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Date", "Image", "Candidates",
                "Width", "Height", "Status"
            ]
        )
        show_table(df.head(50))
        st.caption("History is stored locally on this computer.")
    else:
        st.info("No analysis history is available yet.")


# SESSION STATE
defaults = {
    "analysis_result": None,
    "map_coordinates": None,
    "report_data": None,
    "pdf_path": None,
    "last_saved": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

create_database()


# SIDEBAR
with st.sidebar:

    st.markdown("""
    <div class="brand-box">
        <div class="brand-icon">🌊</div>
        <div class="brand-title">
            Oil Spill Detection &amp;<br>
            Monitoring System
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠  Home", "🕘  Analysis History", "ℹ️  About"],
        label_visibility="collapsed"
    )

    st.markdown("""
    <div class="side-tagline">
        🌍<br>
        <b>Cleaner Oceans<br>Greener Tomorrow</b>
    </div>
    """, unsafe_allow_html=True)


# HEADER
st.markdown("""
<div class="main-header">
    <div class="wave">🌊</div>
    <div>
        <h1>Oil Spill Detection &amp; Monitoring System</h1>
        <div class="sub">
            Satellite Image Based Candidate Screening
        </div>
    </div>
</div>

<div class="warning-banner">
    ⚠ Results are potential candidates, not confirmed oil spills.
</div>
""", unsafe_allow_html=True)


# HOME PAGE
if page == "🏠  Home":

    st.markdown(
        '<div class="upload-panel">',
        unsafe_allow_html=True
    )

    up_col, button_col = st.columns(
        [5, 1.15],
        vertical_alignment="bottom"
    )

    with up_col:
        st.markdown("### ☁️ Upload Satellite Image")
        st.caption("Supported formats: TIF, TIFF, PNG, JPG, JPEG")

        uploaded_file = st.file_uploader(
            "Choose satellite image",
            type=["tif", "tiff", "png", "jpg", "jpeg"],
            key="satellite_image_uploader",
            label_visibility="collapsed"
        )

    with button_col:
        analyze_clicked = st.button(
            "🔎 Analyze Image",
            type="primary",
            use_container_width=True
        )

    st.markdown('</div>', unsafe_allow_html=True)

    if analyze_clicked:

        if uploaded_file is None:
            st.warning("Please choose a satellite image first.")

        else:
            try:
                with st.spinner("Analyzing satellite image..."):

                    image_path = save_uploaded_image(uploaded_file)

                    quality_ok, quality_message = check_image_quality(
                        image_path
                    )

                    if not quality_ok:
                        raise ValueError(quality_message)

                    processed_data = preprocess_image(image_path)
                    processed_image = processed_data["image"]

                    detection_result = detect_oil_spill(
                        processed_image
                    )

                    candidates = detection_result["candidates"]
                    detection_mask = detection_result["mask"]

                    reviewed_candidates = review_candidates(
                        candidates,
                        processed_image.shape
                    )

                    area_result = estimate_area(detection_mask)

                    severity_result = analyze_severity(
                        candidates,
                        processed_image.shape
                    )

                    alert_result = generate_alert(
                        severity_result["priority"],
                        area_result["coverage_percentage"],
                        len(candidates)
                    )

                    save_analysis(
                        uploaded_file.name,
                        len(candidates),
                        processed_image.shape[1],
                        processed_image.shape[0],
                        "Potential candidates - verification required"
                    )

                    report_data = {
                        "Image Name": uploaded_file.name,
                        "Image Width": processed_image.shape[1],
                        "Image Height": processed_image.shape[0],
                        "Image Quality": quality_message,
                        "Detection Method": detection_result["method"],
                        "Potential Candidate Count": len(candidates),
                        "Candidate Pixel Area": area_result["candidate_pixel_area"],
                        "Candidate Coverage Percentage": area_result["coverage_percentage"],
                        "Preliminary Screening Priority": severity_result["priority"],
                        "Alert Status": alert_result["verification_status"],
                        "Alert Message": alert_result["message"],
                        "Verification Status": "Pending Verification",
                        "Important Note": "Potential candidates only; not confirmed oil spills."
                    }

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
                    st.session_state.last_saved = True

                show_success(
                    "Analysis saved to database successfully!"
                )

            except Exception as error:
                st.error(f"Analysis failed: {error}")


    # RESULT CARDS
    result = st.session_state.analysis_result

    if result is not None:

        detection = result["detection_result"]
        reviewed = result["reviewed_candidates"]

        candidate_count = detection.get(
            "candidate_count",
            len(detection.get("candidates", []))
        )

        needs_review = sum(
            1 for item in reviewed
            if item.get("review_status") == "Needs Review"
        )

        valid_count = max(
            0,
            len(reviewed) - needs_review
        )

        image_col, detection_col, screening_col = st.columns(
            [1.15, 1.15, 1]
        )

        with image_col:

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    <span class="step">1</span>
                    Preprocessed Image
                </div>
            """, unsafe_allow_html=True)

            st.image(
                result["processed_image"],
                use_container_width=True,
                clamp=True
            )

            st.markdown('</div>', unsafe_allow_html=True)

        with detection_col:

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    <span class="step">2</span>
                    Candidate Detection
                </div>
            """, unsafe_allow_html=True)

            st.metric(
                "Candidate Regions",
                candidate_count
            )

            st.image(
                result["detection_mask"],
                use_container_width=True,
                clamp=True
            )

            st.markdown('</div>', unsafe_allow_html=True)

        with screening_col:

            st.markdown("""
            <div class="panel">
                <div class="panel-title">
                    <span class="step">3</span>
                    False Detection Screening
                </div>
            """, unsafe_allow_html=True)

            st.markdown(
                f'<h2 style="text-align:center;color:#70e79c !important;">✓ {valid_count} valid candidates found</h2>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<p class="small-muted" style="text-align:center;">After screening</p>',
                unsafe_allow_html=True
            )

            st.markdown("<hr>", unsafe_allow_html=True)

            st.markdown(
                '<p style="text-align:center;"><b>Status:</b></p>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<p class="status-warn" style="text-align:center;">Potential candidates -<br>verification required</p>',
                unsafe_allow_html=True
            )

            st.markdown('</div>', unsafe_allow_html=True)


        # PDF SECTION
        st.write("")

        success_col, pdf_col = st.columns(
            [4, 1.2],
            vertical_alignment="center"
        )

        with success_col:
            st.markdown(
                '<div class="success-banner">✓ Analysis saved to database successfully!</div>',
                unsafe_allow_html=True
            )

        with pdf_col:

            if st.button(
                "📄 Generate PDF Report",
                use_container_width=True
            ):

                try:
                    pdf_path = generate_report(
                        st.session_state.report_data
                    )

                    st.session_state.pdf_path = pdf_path

                    show_success(
                        "PDF report generated successfully."
                    )

                except Exception as error:
                    st.error(f"PDF generation failed: {error}")


        if (
            st.session_state.pdf_path
            and os.path.exists(st.session_state.pdf_path)
        ):

            with open(
                st.session_state.pdf_path,
                "rb"
            ) as pdf_file:

                st.download_button(
                    "⬇ Download PDF",
                    data=pdf_file.read(),
                    file_name=os.path.basename(
                        st.session_state.pdf_path
                    ),
                    mime="application/pdf",
                    use_container_width=True
                )


        # ADDITIONAL DETAILS
        with st.expander(
            "View detailed analysis, alert information and candidate review"
        ):

            st.markdown("#### Candidate review")

            if reviewed:

                candidate_df = pd.DataFrame(reviewed)

                if "review_reasons" in candidate_df.columns:

                    candidate_df["review_reasons"] = (
                        candidate_df["review_reasons"].apply(
                            lambda reasons:
                            ", ".join(reasons)
                            if reasons
                            else "No review flag"
                        )
                    )

                show_table(candidate_df.head(100))

            else:
                st.info(
                    "No potential candidates were identified."
                )


            st.markdown("#### Candidate area estimation")

            area = result["area_result"]

            area_a, area_b = st.columns(2)

            area_a.metric(
                "Candidate Pixel Area",
                f'{area["candidate_pixel_area"]:,} pixels'
            )

            area_b.metric(
                "Candidate Coverage",
                f'{area["coverage_percentage"]}%'
            )

            st.caption(
                "Pixel-based estimate only. Geographic area in square metres "
                "or hectares requires georeferenced image data."
            )


            st.markdown("#### Preliminary screening priority")

            severity = result["severity_result"]

            st.write(f'**Priority:** {severity["priority"]}')
            st.write(severity["message"])


            st.markdown("#### Alert information")

            alert = result["alert_result"]

            alert_table = pd.DataFrame(
                [
                    {"Field": key, "Value": value}
                    for key, value in alert.items()
                ]
            )

            show_table(alert_table)


            st.markdown("#### Candidate location map")

            st.write(
                "Enter coordinates manually. These coordinates are not "
                "extracted automatically from the uploaded image."
            )

            with st.form("candidate_map_form"):

                map_a, map_b = st.columns(2)

                with map_a:
                    latitude = st.number_input(
                        "Latitude",
                        min_value=-90.0,
                        max_value=90.0,
                        value=13.0827,
                        format="%.6f"
                    )

                with map_b:
                    longitude = st.number_input(
                        "Longitude",
                        min_value=-180.0,
                        max_value=180.0,
                        value=80.2707,
                        format="%.6f"
                    )

                map_submit = st.form_submit_button(
                    "Display Candidate Map"
                )

            if map_submit:

                st.session_state.map_coordinates = (
                    latitude,
                    longitude
                )

            if st.session_state.map_coordinates is not None:

                map_lat, map_lon = (
                    st.session_state.map_coordinates
                )

                folium_map = create_spill_map(
                    map_lat,
                    map_lon,
                    severity["priority"]
                )

                st_folium(
                    folium_map,
                    width=None,
                    height=400,
                    key="candidate_location_map"
                )

                st.caption(
                    "The marker uses manually entered coordinates and is "
                    "illustrative; it does not confirm the spill location."
                )


    # HISTORY
    st.markdown("---")
    render_history()


# ANALYSIS HISTORY PAGE
elif page == "🕘  Analysis History":

    render_history()


# ABOUT PAGE
else:

    st.markdown("### ℹ️ About the Project")

    st.markdown("""
    **Oil Spill Detection & Monitoring System** is a software prototype
    that screens uploaded satellite images for dark-region candidates
    that may require further inspection.

    **Main workflow**

    1. Upload a satellite image.
    2. Check image quality and preprocess it.
    3. Detect potential dark-region candidates.
    4. Screen candidate regions for possible look-alikes.
    5. Estimate pixel coverage and assign a preliminary priority.
    6. Generate an alert summary, map view and PDF report.

    **Important limitations**

    - Results are potential candidates, not confirmed oil spills.
    - The current image-screening method is a preliminary dark-region
      method, not a trained machine-learning model.
    - PNG/JPG images support pixel-based area estimates only.
    - Map coordinates are entered manually and are not extracted
      from the image.
    - Candidate results require independent verification.
    """)


st.markdown("""
<div class="footer">
    Oil Spill Detection &amp; Monitoring System ·
    Preliminary Image Screening Prototype
</div>
""", unsafe_allow_html=True)