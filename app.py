
import os
import html
import pandas as pd
import streamlit as st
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
from modules.classification import classify_image


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="OceanGuard | Marine Intelligence",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# DESIGN CSS
# =====================================================

st.markdown("""
<style>

:root {
    --bg: #061522;
    --panel: #102b40;
    --panel2: #153c50;
    --teal: #36d6d0;
    --cyan: #54dff0;
    --text: #f2fbff;
    --muted: #a7c5d5;
}

.stApp {
    background:
        radial-gradient(circle at 70% 0%, #10445a 0%, transparent 35%),
        linear-gradient(135deg, #061522, #09283d, #061522);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1600px;
    padding-top: .8rem !important;
    padding-bottom: 1rem !important;
    padding-left: 1.4rem !important;
    padding-right: 1.4rem !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #071827, #0b2e43, #073849);
    border-right: 1px solid #23647b;
}

[data-testid="stSidebar"] * {
    color: #edfaff;
}

h1, h2, h3, h4 {
    color: #f4fbff !important;
}

p, label {
    color: #d5e8f1;
}

.brand {
    background: linear-gradient(145deg, #10506a, #0a263d);
    border: 1px solid #35a6b8;
    border-radius: 17px;
    text-align: center;
    padding: 17px 8px;
    margin-bottom: 20px;
    box-shadow: 0 0 22px rgba(54,214,208,.13);
}

.brand-logo {
    font-size: 38px;
}

.brand-name {
    font-size: 22px;
    font-weight: 900;
    letter-spacing: 2px;
    color: white;
}

.brand-sub {
    color: #7de3e5;
    font-size: 9px;
    letter-spacing: 1.5px;
    margin-top: 5px;
}

.hero {
    background:
        radial-gradient(circle at 85% 40%, rgba(54,214,208,.23), transparent 25%),
        linear-gradient(110deg, #09243a, #10516a, #09263e);
    border: 1px solid #2b8ba0;
    border-radius: 19px;
    padding: 22px 26px;
    margin-bottom: 13px;
    box-shadow: 0 8px 25px rgba(0,0,0,.22);
}

.kicker {
    color: #70e7e5;
    font-size: 10px;
    font-weight: 900;
    letter-spacing: 3px;
}

.hero-title {
    color: white;
    font-size: 27px;
    font-weight: 900;
    margin-top: 7px;
}

.hero-sub {
    color: #c3e5ee;
    font-size: 12px;
    margin-top: 5px;
}

.section-title {
    color: #e9faff;
    font-size: 16px;
    font-weight: 850;
    margin: 5px 0 9px;
}

.panel {
    background: linear-gradient(145deg, #12384d, #0c263a);
    border: 1px solid #2d7188;
    border-radius: 14px;
    padding: 13px;
    margin-bottom: 10px;
}

.metric {
    background: linear-gradient(145deg, #17465c, #10283c);
    border: 1px solid #347e96;
    border-radius: 13px;
    padding: 12px;
    min-height: 88px;
}

.metric-label {
    color: #a9d6e2;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.metric-value {
    color: white;
    font-size: 21px;
    font-weight: 900;
    margin-top: 6px;
    overflow-wrap: anywhere;
}

.metric-note {
    color: #a9cbd8;
    font-size: 10px;
    margin-top: 3px;
}

.notice {
    background: #39321e;
    border-left: 4px solid #edc35d;
    border-radius: 8px;
    padding: 9px 13px;
    color: #fff0c7;
    font-size: 11px;
    margin-bottom: 13px;
}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(90deg, #087eaa, #087fc0) !important;
    color: white !important;
    border: 1px solid #50c8d8 !important;
    border-radius: 9px !important;
    font-weight: 800 !important;
    min-height: 38px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #079ab5 !important;
}

div[data-testid="stFileUploader"] {
    background: #102e43;
    border: 1px dashed #4caec1;
    border-radius: 10px;
    padding: 7px;
}

div[data-testid="stFileUploader"] * {
    color: white !important;
}

div[data-testid="stFileUploaderDropzone"] {
    background: #153b50;
}

.stTextInput input,
.stNumberInput input {
    background: #edf7fb !important;
    color: #102c40 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #315d75;
    border-radius: 10px;
}

[data-testid="stAlert"] {
    border-radius: 9px;
}

details {
    background: #102b40;
    border: 1px solid #2b6178;
    border-radius: 10px;
}

.footer {
    text-align: center;
    color: #8db7c8;
    font-size: 10px;
    border-top: 1px solid #28516a;
    padding-top: 12px;
    margin-top: 15px;
}

@media (max-width: 900px) {
    .hero-title {
        font-size: 21px;
    }
    .block-container {
        padding-left: .6rem !important;
        padding-right: .6rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HTML HELPERS
# =====================================================

def show_html(content):
    st.html(content)


def metric_card(label, value, note=""):
    show_html(f"""
    <div class="metric">
        <div class="metric-label">{html.escape(str(label))}</div>
        <div class="metric-value">{html.escape(str(value))}</div>
        <div class="metric-note">{html.escape(str(note))}</div>
    </div>
    """)


def section(title):
    show_html(
        f'<div class="section-title">{html.escape(title)}</div>'
    )


# =====================================================
# CLASSIFICATION
# =====================================================

def get_classification_and_priority(
    classification_result,
    candidates,
    image_shape,
    area_result
):

    raw = str(
        classification_result.get("status", "UNCERTAIN")
    ).strip().upper().replace("_", " ").replace("-", " ")

    if raw in ["OIL", "OIL SPILL"]:

        classification = "OIL"

        severity = analyze_severity(
            candidates,
            image_shape
        )

        alert = generate_alert(
            severity["priority"],
            area_result["coverage_percentage"],
            len(candidates)
        )

    elif raw in ["NO OIL", "NOOIL"]:

        classification = "NO OIL"

        severity = {
            "priority": "Not Applicable",
            "message": "No-Oil classification. Priority is not assigned."
        }

        alert = {
            "verification_status": "No Oil",
            "message": "No oil-spill alert generated."
        }

    elif raw in ["LOOK ALIKE", "LOOKALIKE"]:

        classification = "LOOK-ALIKE"

        severity = {
            "priority": "Not Applicable",
            "message": "Manual verification is required."
        }

        alert = {
            "verification_status": "Manual Review",
            "message": "Possible look-alike image."
        }

    else:

        classification = "UNCERTAIN"

        severity = {
            "priority": "Pending Verification",
            "message": "Image classification is uncertain."
        }

        alert = {
            "verification_status": "Pending Verification",
            "message": "Manual verification is required."
        }

    return classification, severity, alert


# =====================================================
# DATABASE
# =====================================================

create_database()

defaults = {
    "analysis_result": None,
    "report_data": None,
    "pdf_path": None,
    "map_coordinates": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    show_html("""
    <div class="brand">
        <div class="brand-logo">🌊</div>
        <div class="brand-name">OCEANGUARD</div>
        <div class="brand-sub">MARINE ENVIRONMENTAL MONITORING</div>
    </div>
    """)

    st.markdown("### Workspace")

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📋 Analysis History",
            "ℹ️ Project Information"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### Analysis Workflow")

    st.caption("01  Upload satellite image")
    st.caption("02  Image quality check")
    st.caption("03  Classification")
    st.caption("04  Candidate detection")
    st.caption("05  False detection review")
    st.caption("06  Area and priority")
    st.caption("07  Report generation")

    show_html("""
    <div class="panel" style="text-align:center;">
        🌍<br><b>Cleaner Oceans</b><br>
        <span style="color:#8ed9e0;">Greener Tomorrow</span>
    </div>
    """)


# =====================================================
# HEADER
# =====================================================

show_html("""
<div class="hero">
    <div class="kicker">MARINE ENVIRONMENTAL INTELLIGENCE</div>
    <div class="hero-title">🌊 OceanGuard Dashboard</div>
    <div class="hero-sub">
        Oil Spill Detection & Monitoring System
        &nbsp; • &nbsp; Satellite Image Analysis
    </div>
</div>
<div class="notice">
    ⚠️ Preliminary image screening only.
    Dark-region candidates are not independently confirmed oil spills.
</div>
""")


# =====================================================
# DASHBOARD PAGE
# =====================================================

if page == "🏠 Dashboard":

    result = st.session_state.analysis_result

    # -------------------------------------------------
    # TOP SUMMARY CARDS
    # -------------------------------------------------

    if result:

        area = result["area_result"]
        classification = result["classification"]
        priority = result["severity_result"]["priority"]
        candidate_count = len(
            result["detection_result"].get("candidates", [])
        )

        summary = [
            ("CLASSIFICATION", classification, "Image similarity"),
            ("CANDIDATES", candidate_count, "Potential dark regions"),
            ("PRIORITY", priority, "Preliminary screening"),
            ("COVERAGE", f'{area["coverage_percentage"]}%', "Pixel estimate")
        ]

    else:

        summary = [
            ("CLASSIFICATION", "—", "Awaiting analysis"),
            ("CANDIDATES", "—", "Awaiting analysis"),
            ("PRIORITY", "—", "Awaiting analysis"),
            ("COVERAGE", "—", "Awaiting analysis")
        ]

    cols = st.columns(4)

    for col, item in zip(cols, summary):
        with col:
            metric_card(item[0], item[1], item[2])

    st.write("")

    # -------------------------------------------------
    # MAIN DASHBOARD GRID
    # -------------------------------------------------

    left, right = st.columns([1.05, 1.35], gap="medium")

    # IMAGE UPLOAD

    with left:

        section("🛰️ Satellite Image Upload")

        with st.container(border=True):

            uploaded_file = st.file_uploader(
                "Choose satellite image",
                type=["tif", "tiff", "png", "jpg", "jpeg"],
                key="satellite_image_uploader"
            )

            if uploaded_file:
                st.caption(
                    f"{uploaded_file.name} | "
                    f"{uploaded_file.size / 1024:.1f} KB"
                )

                try:
                    from PIL import Image
                    import io

                    preview = Image.open(
                        io.BytesIO(uploaded_file.getvalue())
                    )

                    st.image(
                        preview,
                        use_container_width=True
                    )

                except Exception:
                    st.info("Preview unavailable for this image format.")

            analyze_clicked = st.button(
                "🔎 ANALYZE IMAGE",
                type="primary",
                use_container_width=True
            )

    # ANALYSIS RESULTS

    with right:

        section("📊 Analysis Results")

        if result:

            cls = result["classification_result"]
            sev = result["severity_result"]
            alert = result["alert_result"]
            area = result["area_result"]

            r1, r2 = st.columns(2)

            with r1:
                metric_card(
                    "Image Class",
                    result["classification"],
                    f'{cls.get("confidence", 0)}% similarity'
                )

            with r2:
                metric_card(
                    "Priority",
                    sev["priority"],
                    "Preliminary screening"
                )

            r3, r4 = st.columns(2)

            with r3:
                metric_card(
                    "Area Coverage",
                    f'{area["coverage_percentage"]}%',
                    "Image pixel coverage"
                )

            with r4:
                metric_card(
                    "Alert Status",
                    alert.get("verification_status", "Pending"),
                    "Verification status"
                )

            st.caption(
                alert.get("message", "")
            )

        else:

            st.info(
                "Upload a satellite image and click Analyze Image "
                "to view the results here."
            )

    # -------------------------------------------------
    # RUN ANALYSIS
    # -------------------------------------------------

    if analyze_clicked:

        if uploaded_file is None:

            st.warning("Please upload an image first.")

        else:

            try:

                with st.spinner("Analyzing satellite image..."):

                    image_path = save_uploaded_image(uploaded_file)

                    quality_ok, quality_message = check_image_quality(
                        image_path
                    )

                    if not quality_ok:
                        raise ValueError(quality_message)

                    classification_result = classify_image(image_path)

                    processed_data = preprocess_image(image_path)
                    processed_image = processed_data["image"]

                    detection_result = detect_oil_spill(processed_image)

                    candidates = detection_result.get("candidates", [])
                    detection_mask = detection_result["mask"]

                    reviewed_candidates = review_candidates(
                        candidates,
                        processed_image.shape
                    )

                    needs_review = sum(
                        1 for item in reviewed_candidates
                        if item.get("review_status") == "Needs Review"
                    )

                    area_result = estimate_area(detection_mask)

                    classification, severity_result, alert_result = (
                        get_classification_and_priority(
                            classification_result,
                            candidates,
                            processed_image.shape,
                            area_result
                        )
                    )

                    status_text = (
                        f"{classification} | "
                        f"Priority: {severity_result['priority']}"
                    )

                    save_analysis(
                        uploaded_file.name,
                        len(candidates),
                        processed_image.shape[1],
                        processed_image.shape[0],
                        status_text
                    )

                    report_data = {
                        "Image Name": uploaded_file.name,
                        "Image Width": processed_image.shape[1],
                        "Image Height": processed_image.shape[0],
                        "Image Quality": quality_message,
                        "Image Classification": classification,
                        "Classification Confidence": classification_result.get("confidence", 0),
                        "Classification Method": classification_result.get("message", ""),
                        "Matched Reference File": classification_result.get("reference_file", "None"),
                        "Potential Candidate Count": len(candidates),
                        "Candidates Requiring Review": needs_review,
                        "Candidate Pixel Area": area_result["candidate_pixel_area"],
                        "Candidate Coverage Percentage": area_result["coverage_percentage"],
                        "Preliminary Screening Priority": severity_result["priority"],
                        "Priority Message": severity_result.get("message", ""),
                        "Alert Status": alert_result.get("verification_status", "Pending Verification"),
                        "Alert Message": alert_result.get("message", ""),
                        "Important Note": (
                            "Dataset similarity is preliminary. "
                            "Dark-region candidates are not confirmed oil spills."
                        )
                    }

                    st.session_state.analysis_result = {
                        "processed_image": processed_image,
                        "detection_mask": detection_mask,
                        "detection_result": detection_result,
                        "reviewed_candidates": reviewed_candidates,
                        "area_result": area_result,
                        "severity_result": severity_result,
                        "alert_result": alert_result,
                        "classification_result": classification_result,
                        "classification": classification,
                        "image_name": uploaded_file.name
                    }

                    st.session_state.report_data = report_data
                    st.session_state.pdf_path = None

                st.success("Analysis completed successfully.")
                st.rerun()

            except Exception as error:
                st.error(f"Analysis failed: {error}")

    # REFRESH RESULT AFTER ANALYSIS

    result = st.session_state.analysis_result

    # -------------------------------------------------
    # IMAGE PROCESSING PANELS
    # -------------------------------------------------

    if result:

        st.markdown("---")

        section("🖼️ Image Processing")

        img_col, mask_col = st.columns(2)

        with img_col:
            with st.container(border=True):
                st.markdown("**Preprocessed Satellite Image**")
                st.image(
                    result["processed_image"],
                    use_container_width=True,
                    clamp=True
                )

        with mask_col:
            with st.container(border=True):
                st.markdown("**Candidate Detection Mask**")
                st.image(
                    result["detection_mask"],
                    use_container_width=True,
                    clamp=True
                )

        # SMALL RESULT PANELS

        st.markdown("---")

        bottom1, bottom2, bottom3 = st.columns([1, 1, 1.2])

        with bottom1:

            with st.container(border=True):

                st.markdown("**🛡️ False Detection Review**")

                reviewed = result["reviewed_candidates"]

                flagged = sum(
                    1 for item in reviewed
                    if item.get("review_status") == "Needs Review"
                )

                metric_card(
                    "Needs Review",
                    flagged,
                    "Shape-based flags"
                )

                with st.expander("Candidate details"):

                    if reviewed:

                        df = pd.DataFrame(reviewed)

                        if "review_reasons" in df.columns:
                            df["review_reasons"] = (
                                df["review_reasons"].apply(
                                    lambda x: ", ".join(x) if x else "No flag"
                                )
                            )

                        st.dataframe(
                            df,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:
                        st.info("No candidates found.")

        with bottom2:

            with st.container(border=True):

                st.markdown("**📄 PDF Report**")

                if st.button(
                    "Generate PDF",
                    use_container_width=True
                ):

                    try:
                        st.session_state.pdf_path = generate_report(
                            st.session_state.report_data
                        )
                        st.success("PDF created.")

                    except Exception as error:
                        st.error(f"PDF error: {error}")

                pdf_path = st.session_state.pdf_path

                if pdf_path and os.path.exists(pdf_path):

                    with open(pdf_path, "rb") as f:

                        st.download_button(
                            "⬇ Download PDF",
                            data=f.read(),
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            use_container_width=True
                        )

        with bottom3:

            with st.container(border=True):

                st.markdown("**🗺️ Ocean Location Map**")

                st.caption(
                    "Manual coordinates. Not extracted automatically."
                )

                with st.form("map_form"):

                    lat = st.number_input(
                        "Latitude",
                        min_value=-90.0,
                        max_value=90.0,
                        value=13.0827,
                        format="%.5f"
                    )

                    lon = st.number_input(
                        "Longitude",
                        min_value=-180.0,
                        max_value=180.0,
                        value=80.2707,
                        format="%.5f"
                    )

                    map_submit = st.form_submit_button(
                        "Display Map",
                        use_container_width=True
                    )

                if map_submit:
                    st.session_state.map_coordinates = (lat, lon)

                if st.session_state.map_coordinates:

                    map_lat, map_lon = st.session_state.map_coordinates

                    map_object = create_spill_map(
                        map_lat,
                        map_lon,
                        result["severity_result"]["priority"]
                    )

                    st_folium(
                        map_object,
                        width=None,
                        height=220,
                        key="ocean_guard_map"
                    )

    # -------------------------------------------------
    # RECENT HISTORY STRIP
    # -------------------------------------------------

    st.markdown("---")

    section("📋 Recent Analysis History")

    try:

        records = get_history()

        if records:

            df = pd.DataFrame(
                records,
                columns=[
                    "ID", "Date", "Image", "Candidates",
                    "Width", "Height", "Status"
                ]
            )

            st.dataframe(
                df.head(3),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.caption("No previous analyses available.")

    except Exception as error:
        st.error(f"History error: {error}")


# =====================================================
# HISTORY PAGE
# =====================================================

elif page == "📋 Analysis History":

    section("📋 Complete Analysis History")

    try:

        records = get_history()

        if records:

            df = pd.DataFrame(
                records,
                columns=[
                    "ID", "Date", "Image", "Candidates",
                    "Width", "Height", "Status"
                ]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No analysis history available.")

    except Exception as error:
        st.error(f"Unable to load history: {error}")


# =====================================================
# PROJECT INFORMATION PAGE
# =====================================================

else:

    section("ℹ️ About OceanGuard")

    with st.container(border=True):

        st.markdown("### 🌊 Oil Spill Detection & Monitoring System")

        st.write(
            "OceanGuard is an academic software prototype for "
            "preliminary satellite image screening and candidate review."
        )

        st.markdown("### Workflow")

        st.markdown("""
        - Satellite image upload
        - Image quality check
        - Dataset similarity classification
        - Image preprocessing
        - Dark-region candidate detection
        - False detection screening
        - Candidate area estimation
        - Preliminary priority and alerts
        - Manual map display
        - PDF report and analysis history
        """)

        st.markdown("### Limitations")

        st.markdown("""
        - Dataset similarity is a preliminary method.
        - A small dataset cannot guarantee accuracy on unseen images.
        - Dark-region candidates are not confirmed oil spills.
        - Map coordinates are entered manually.
        - Results require independent verification.
        """)


# =====================================================
# FOOTER
# =====================================================

show_html("""
<div class="footer">
    🌊 OCEANGUARD | OIL SPILL DETECTION & MONITORING SYSTEM
    <br>
    Academic Software Prototype • Preliminary Image Screening
</div>
""")
