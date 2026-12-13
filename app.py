
import os
import html
import io
import pandas as pd
import streamlit as st
from PIL import Image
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


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="OceanGuard | Marine Intelligence",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# PREMIUM MARINE UI THEME
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #061522;
    --panel: #0d2639;
    --panel2: #12364b;
    --border: #24536b;
    --cyan: #48d9e5;
    --teal: #32c9bd;
    --white: #f4fbff;
    --muted: #91adbd;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 75% 0%, rgba(13,105,130,.30), transparent 38%),
        radial-gradient(ellipse at 0% 45%, rgba(10,67,91,.20), transparent 35%),
        linear-gradient(135deg, #04121e, #092338 55%, #061522);
    color: var(--white);
}

[data-testid="stHeader"] {
    background: rgba(4,18,30,.2);
}

[data-testid="stToolbar"] {
    right: 1rem;
}

.block-container {
    max-width: 1600px;
    padding-top: 1.3rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #061522, #0a2b40 65%, #07394b);
    border-right: 1px solid #1c5269;
}

[data-testid="stSidebar"] * {
    color: #eaf8ff;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(30,75,97,.30);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 11px;
    margin-bottom: 5px;
    transition: .2s;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(44,151,173,.20);
    border-color: #28758b;
}

/* HEADINGS */

h1, h2, h3, h4 {
    color: #f3fbff !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

p, label, span {
    color: inherit;
}

/* BRAND */

.brand {
    text-align: center;
    padding: 22px 12px;
    margin-bottom: 22px;
    border-radius: 18px;
    background:
        radial-gradient(circle at 50% 0%, rgba(66,221,225,.23), transparent 65%),
        linear-gradient(145deg, #123e55, #071c2d);
    border: 1px solid #2b7187;
    box-shadow: 0 12px 35px rgba(0,0,0,.20);
}

.brand-icon {
    font-size: 43px;
    margin-bottom: 5px;
}

.brand-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 3px;
    color: white;
}

.brand-subtitle {
    color: #75dfe2;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-top: 5px;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    min-height: 205px;
    padding: 30px 34px;
    margin-bottom: 20px;
    border-radius: 22px;
    border: 1px solid #28748c;
    background:
        radial-gradient(circle at 83% 50%, rgba(57,221,225,.24), transparent 22%),
        radial-gradient(circle at 90% 20%, rgba(30,145,176,.22), transparent 35%),
        linear-gradient(110deg, #0a263c 0%, #10475d 55%, #0b2b42 100%);
    box-shadow: 0 15px 45px rgba(0,0,0,.25);
}

.hero:after {
    content: "〰";
    position: absolute;
    right: 4%;
    bottom: -55px;
    font-size: 190px;
    line-height: 1;
    color: rgba(102,232,229,.10);
    transform: rotate(-12deg);
}

.hero-kicker {
    color: #69e4e2;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 10px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    color: #ffffff;
    font-size: 36px;
    font-weight: 800;
    line-height: 1.2;
}

.hero-description {
    color: #c1e1ed;
    font-size: 13px;
    margin-top: 10px;
}

.hero-status {
    display: inline-block;
    margin-top: 17px;
    padding: 7px 13px;
    border-radius: 30px;
    color: #a7f6e8;
    background: rgba(25,160,140,.17);
    border: 1px solid rgba(91,222,194,.40);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

/* SECTION TITLES */

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    color: #eafaff;
    font-size: 17px;
    font-weight: 800;
    margin: 18px 0 12px;
}

.section-caption {
    color: #8eafc1;
    font-size: 11px;
    margin-top: -8px;
    margin-bottom: 12px;
}

/* METRIC CARDS */

.metric-card {
    position: relative;
    overflow: hidden;
    min-height: 118px;
    padding: 17px;
    border-radius: 16px;
    border: 1px solid #28566e;
    background:
        linear-gradient(145deg, rgba(22,67,88,.95), rgba(10,34,52,.98));
    box-shadow: 0 8px 24px rgba(0,0,0,.17);
}

.metric-card:after {
    content: "";
    position: absolute;
    width: 90px;
    height: 90px;
    right: -35px;
    top: -35px;
    border-radius: 50%;
    border: 1px solid rgba(79,220,225,.17);
    box-shadow: 0 0 0 12px rgba(79,220,225,.035);
}

.metric-label {
    color: #9bc7d5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.1px;
}

.metric-value {
    color: #ffffff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin-top: 9px;
    overflow-wrap: anywhere;
}

.metric-note {
    color: #83a9ba;
    font-size: 10px;
    margin-top: 5px;
}

/* PANELS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(13,38,57,.72);
    border: 1px solid #28556b;
    border-radius: 15px;
}

.panel-label {
    color: #dff8ff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 10px;
}

/* NOTICE */

.notice {
    padding: 12px 16px;
    margin: 12px 0 18px;
    border-radius: 10px;
    background: rgba(126,91,28,.18);
    border: 1px solid rgba(230,184,82,.38);
    border-left: 4px solid #e8bd60;
    color: #f6e4b9;
    font-size: 11px;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(100deg, #087ca6, #12a7b6) !important;
    color: white !important;
    border: 1px solid #50d3df !important;
    border-radius: 10px !important;
    min-height: 42px;
    font-weight: 800 !important;
    letter-spacing: .3px;
    transition: .2s;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(100deg, #0a9ab9, #19c3bd) !important;
    border-color: #8af2ed !important;
    transform: translateY(-1px);
}

/* UPLOADER */

[data-testid="stFileUploader"] {
    background: rgba(14,48,68,.8);
    border: 1px dashed #3c9caf;
    border-radius: 12px;
    padding: 10px;
}

[data-testid="stFileUploader"] * {
    color: #eafaff !important;
}

[data-testid="stFileUploaderDropzone"] {
    background: #12384d;
}

/* INPUTS */

.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background: #eaf5f8 !important;
    color: #102c40 !important;
    border-radius: 8px !important;
}

[data-baseweb="select"] > div {
    background: #12364b;
    border-color: #2b7188;
}

/* DATA TABLE */

[data-testid="stDataFrame"] {
    border: 1px solid #28566d;
    border-radius: 12px;
    overflow: hidden;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 11px;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: rgba(13,43,61,.75);
    border: 1px solid #28566d;
    border-radius: 11px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #789eaf;
    font-size: 10px;
    letter-spacing: 1px;
    padding: 22px 5px 8px;
    margin-top: 25px;
    border-top: 1px solid #214b61;
}

/* RESPONSIVE */

@media(max-width: 900px) {
    .hero-title {
        font-size: 26px;
    }
    .block-container {
        padding-left: .8rem !important;
        padding-right: .8rem !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# REUSABLE UI HELPERS
# =========================================================

def show_html(content):
    st.html(content)


def section(title, caption=None):
    show_html(
        f'<div class="section-heading">{html.escape(str(title))}</div>'
    )
    if caption:
        show_html(
            f'<div class="section-caption">{html.escape(str(caption))}</div>'
        )


def metric_card(label, value, note=""):
    show_html(f"""
    <div class="metric-card">
        <div class="metric-label">{html.escape(str(label))}</div>
        <div class="metric-value">{html.escape(str(value))}</div>
        <div class="metric-note">{html.escape(str(note))}</div>
    </div>
    """)


def make_dataframe(records):
    return pd.DataFrame(
        records,
        columns=[
            "ID",
            "Date",
            "Image",
            "Candidates",
            "Width",
            "Height",
            "Status"
        ]
    )


# =========================================================
# CLASSIFICATION AND PRIORITY
# =========================================================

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


# =========================================================
# ANALYTICS DASHBOARD
# =========================================================

def render_analytics():

    section(
        "📊 Analytics Overview",
        "Visual summary of previously saved image analyses."
    )

    records = get_history()

    if not records:
        st.info("No analysis records available yet. Analyse images first.")
        return

    df = make_dataframe(records)

    df["Candidates"] = pd.to_numeric(
        df["Candidates"],
        errors="coerce"
    ).fillna(0)

    total_images = len(df)
    total_candidates = int(df["Candidates"].sum())
    average_candidates = round(df["Candidates"].mean(), 2)

    verification_count = int(
        df["Status"].astype(str).str.contains(
            "verification|pending|manual review",
            case=False,
            na=False
        ).sum()
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("TOTAL IMAGES", total_images, "Saved analyses")

    with c2:
        metric_card("TOTAL CANDIDATES", total_candidates, "Potential dark regions")

    with c3:
        metric_card("AVERAGE CANDIDATES", average_candidates, "Per image")

    with c4:
        metric_card("NEEDS REVIEW", verification_count, "Based on saved status")

    st.write("")

    left, right = st.columns([1.4, 1])

    with left:
        with st.container(border=True):
            section("Candidate Distribution")
            chart_df = df[["Image", "Candidates"]].copy()
            chart_df["Image"] = chart_df["Image"].astype(str).str.slice(0, 25)
            chart_df = chart_df.set_index("Image")
            st.bar_chart(chart_df)

    with right:
        with st.container(border=True):
            section("Analysis Status")
            status_counts = (
                df["Status"]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
            )
            st.bar_chart(status_counts)

    section("Recent Analysis Records")
    st.dataframe(
        df.head(20),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Analytics reflects saved history fields only. "
        "It does not represent verified oil-spill counts or accuracy."
    )


# =========================================================
# DATABASE AND SESSION STATE
# =========================================================

create_database()

defaults = {
    "analysis_result": None,
    "report_data": None,
    "pdf_path": None,
    "map_coordinates": None,
    "original_image": None,
    "comparison_image": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    show_html("""
    <div class="brand">
        <div class="brand-icon">🌊</div>
        <div class="brand-title">OCEANGUARD</div>
        <div class="brand-subtitle">MARINE INTELLIGENCE SYSTEM</div>
    </div>
    """)

    st.markdown("### WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📊 Analytics",
            "🖼️ Image Comparison",
            "🗺️ Map Monitoring",
            "🌱 Environmental Summary",
            "📋 Analysis History",
            "ℹ️ Project Information"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("### ANALYSIS WORKFLOW")

    workflow = [
        "01  Satellite image upload",
        "02  Image quality check",
        "03  Image classification",
        "04  Candidate detection",
        "05  False detection review",
        "06  Area and priority",
        "07  Report generation"
    ]

    for item in workflow:
        st.caption(item)

    st.markdown("---")

    show_html("""
    <div style="
        text-align:center;
        padding:16px 8px;
        background:rgba(28,104,119,.18);
        border:1px solid #28677b;
        border-radius:13px;">
        <div style="font-size:27px;">🌍</div>
        <b style="color:#e9fbff;">Cleaner Oceans</b>
        <div style="color:#64dcd9;font-size:11px;">
            Greener Tomorrow
        </div>
    </div>
    """)


# =========================================================
# MAIN HERO HEADER
# =========================================================

show_html("""
<div class="hero">
    <div class="hero-kicker">
        MARINE ENVIRONMENTAL INTELLIGENCE
    </div>

    <div class="hero-title">
        🌊 OceanGuard
    </div>

    <div class="hero-description">
        Oil Spill Detection & Monitoring System
        &nbsp; • &nbsp;
        Satellite Image Analysis
    </div>

    <div class="hero-status">
        ● IMAGE SCREENING WORKSPACE
    </div>
</div>

<div class="notice">
    ⚠ Preliminary screening prototype.
    Dark-region candidates are not independently confirmed oil spills.
</div>
""")


# =========================================================
# DASHBOARD PAGE
# =========================================================

if page == "🏠 Dashboard":

    result = st.session_state.analysis_result

    section(
        "Operational Dashboard",
        "Upload, analyse and review satellite images."
    )

    # TOP KPI CARDS

    if result:

        area = result["area_result"]
        classification = result["classification"]
        priority = result["severity_result"]["priority"]

        candidate_count = len(
            result["detection_result"].get("candidates", [])
        )

        summary = [
            ("IMAGE CLASS", classification, "Reference similarity"),
            ("CANDIDATES", candidate_count, "Potential dark regions"),
            ("PRIORITY", priority, "Preliminary screening"),
            ("COVERAGE", f'{area["coverage_percentage"]}%', "Pixel estimate")
        ]

    else:

        summary = [
            ("IMAGE CLASS", "—", "Awaiting analysis"),
            ("CANDIDATES", "—", "Awaiting analysis"),
            ("PRIORITY", "—", "Awaiting analysis"),
            ("COVERAGE", "—", "Awaiting analysis")
        ]

    cols = st.columns(4)

    for col, item in zip(cols, summary):
        with col:
            metric_card(item[0], item[1], item[2])

    st.write("")

    # UPLOAD AND RESULTS

    left, right = st.columns([1, 1.25], gap="large")

    with left:

        with st.container(border=True):

            section("🛰️ Satellite Image Upload")

            uploaded_file = st.file_uploader(
                "Select satellite image",
                type=["tif", "tiff", "png", "jpg", "jpeg"],
                key="satellite_image_uploader"
            )

            if uploaded_file:

                st.caption(
                    f"{uploaded_file.name}  |  "
                    f"{uploaded_file.size / 1024:.1f} KB"
                )

                try:
                    preview = Image.open(
                        io.BytesIO(uploaded_file.getvalue())
                    )
                    st.image(
                        preview,
                        use_container_width=True
                    )
                    st.session_state.original_image = preview.copy()

                except Exception:
                    st.warning("Image preview is unavailable.")

            analyze_clicked = st.button(
                "🔎  ANALYZE IMAGE",
                type="primary",
                use_container_width=True
            )

    with right:

        with st.container(border=True):

            section("📊 Latest Analysis Results")

            if result:

                r1, r2 = st.columns(2)

                with r1:
                    metric_card(
                        "CLASSIFICATION",
                        result["classification"],
                        "Image similarity result"
                    )

                with r2:
                    metric_card(
                        "PRIORITY",
                        result["severity_result"]["priority"],
                        "Preliminary screening"
                    )

                r3, r4 = st.columns(2)

                with r3:
                    metric_card(
                        "COVERAGE",
                        f'{result["area_result"]["coverage_percentage"]}%',
                        "Pixel coverage estimate"
                    )

                with r4:
                    metric_card(
                        "ALERT STATUS",
                        result["alert_result"].get(
                            "verification_status", "Pending"
                        ),
                        "Verification status"
                    )

                st.info(
                    result["alert_result"].get("message", "")
                )

            else:
                st.info(
                    "Upload an image and select Analyze Image "
                    "to display the analysis results."
                )

    # RUN ANALYSIS

    if analyze_clicked:

        if uploaded_file is None:

            st.warning("Please upload an image first.")

        else:

            try:

                with st.spinner("Processing satellite image..."):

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
                        "Classification Confidence": classification_result.get(
                            "confidence", 0
                        ),
                        "Classification Method": classification_result.get(
                            "message", ""
                        ),
                        "Matched Reference File": classification_result.get(
                            "reference_file", "None"
                        ),
                        "Potential Candidate Count": len(candidates),
                        "Candidates Requiring Review": needs_review,
                        "Candidate Pixel Area": area_result["candidate_pixel_area"],
                        "Candidate Coverage Percentage": area_result[
                            "coverage_percentage"
                        ],
                        "Preliminary Screening Priority": severity_result[
                            "priority"
                        ],
                        "Priority Message": severity_result.get("message", ""),
                        "Alert Status": alert_result.get(
                            "verification_status", "Pending Verification"
                        ),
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

                st.success("Image analysis completed.")
                st.rerun()

            except Exception as error:
                st.error(f"Analysis failed: {error}")

    # REFRESH RESULT

    result = st.session_state.analysis_result

    # IMAGE PROCESSING

    if result:

        st.markdown("---")

        section(
            "🖼️ Image Processing Workspace",
            "View the processed image and detected candidate mask."
        )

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

        # DETAILS

        st.markdown("---")

        section("Analysis Details")

        d1, d2, d3 = st.columns(3)

        with d1:
            with st.container(border=True):

                st.markdown("**🛡️ False Detection Review**")

                reviewed = result["reviewed_candidates"]

                flagged = sum(
                    1 for item in reviewed
                    if item.get("review_status") == "Needs Review"
                )

                metric_card(
                    "NEEDS REVIEW",
                    flagged,
                    "Shape-based flags"
                )

                with st.expander("View candidate details"):

                    if reviewed:

                        candidate_df = pd.DataFrame(reviewed)

                        if "review_reasons" in candidate_df.columns:
                            candidate_df["review_reasons"] = (
                                candidate_df["review_reasons"].apply(
                                    lambda x: ", ".join(x) if x else "No flag"
                                )
                            )

                        st.dataframe(
                            candidate_df,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:
                        st.info("No candidates found.")

        with d2:
            with st.container(border=True):

                st.markdown("**📄 PDF Analysis Report**")

                if st.button(
                    "Generate PDF Report",
                    use_container_width=True
                ):

                    try:
                        st.session_state.pdf_path = generate_report(
                            st.session_state.report_data
                        )
                        st.success("PDF report generated.")

                    except Exception as error:
                        st.error(f"PDF error: {error}")

                pdf_path = st.session_state.pdf_path

                if pdf_path and os.path.exists(pdf_path):

                    with open(pdf_path, "rb") as file:
                        st.download_button(
                            "⬇ Download PDF",
                            data=file.read(),
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            use_container_width=True
                        )

        with d3:
            with st.container(border=True):

                st.markdown("**📍 Map Location**")

                st.caption(
                    "Enter coordinates manually. "
                    "The system does not automatically locate the spill."
                )

                with st.form("dashboard_map_form"):

                    latitude = st.number_input(
                        "Latitude",
                        min_value=-90.0,
                        max_value=90.0,
                        value=13.0827,
                        format="%.5f"
                    )

                    longitude = st.number_input(
                        "Longitude",
                        min_value=-180.0,
                        max_value=180.0,
                        value=80.2707,
                        format="%.5f"
                    )

                    map_submit = st.form_submit_button(
                        "Display Location",
                        use_container_width=True
                    )

                if map_submit:
                    st.session_state.map_coordinates = (
                        latitude,
                        longitude
                    )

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
                        height=250,
                        key="dashboard_location_map"
                    )

    # RECENT HISTORY

    st.markdown("---")

    section("📋 Recent Analysis Activity")

    try:

        records = get_history()

        if records:
            df = make_dataframe(records)
            st.dataframe(
                df.head(5),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.caption("No previous analyses available.")

    except Exception as error:
        st.error(f"History error: {error}")


# =========================================================
# ANALYTICS PAGE
# =========================================================

elif page == "📊 Analytics":

    render_analytics()


# =========================================================
# IMAGE COMPARISON PAGE
# =========================================================

elif page == "🖼️ Image Comparison":

    section(
        "Image Comparison Studio",
        "Compare an uploaded image with the most recent processed result."
    )

    result = st.session_state.analysis_result

    if result is None:

        st.info(
            "First analyse an image from the Dashboard. "
            "Then return here to compare the original and processed image."
        )

    else:

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.markdown("**Original Uploaded Image**")

                comparison_upload = st.file_uploader(
                    "Upload the same original image",
                    type=["png", "jpg", "jpeg", "tif", "tiff"],
                    key="comparison_upload"
                )

                if comparison_upload:

                    try:
                        original = Image.open(
                            io.BytesIO(comparison_upload.getvalue())
                        )

                        st.session_state.comparison_image = original.copy()

                    except Exception:
                        st.error("Unable to open this image.")

                if st.session_state.comparison_image is not None:

                    st.image(
                        st.session_state.comparison_image,
                        use_container_width=True
                    )

                else:
                    st.caption("Upload the original image to compare.")

        with right:

            with st.container(border=True):

                st.markdown("**Processed Image**")

                st.image(
                    result["processed_image"],
                    use_container_width=True,
                    clamp=True
                )

        st.markdown("---")

        section("Detection Mask")

        st.image(
            result["detection_mask"],
            use_container_width=True,
            clamp=True
        )

        st.caption(
            "This is a visual comparison of the uploaded image "
            "and the system's processed output."
        )


# =========================================================
# MAP MONITORING PAGE
# =========================================================

elif page == "🗺️ Map Monitoring":

    section(
        "Ocean Map Monitoring",
        "Display a manually entered location on the interactive map."
    )

    with st.container(border=True):

        st.markdown("### Location Coordinates")

        st.caption(
            "Coordinates must be supplied manually. "
            "They are not extracted from the image automatically."
        )

        current = st.session_state.map_coordinates

        default_lat = current[0] if current else 13.0827
        default_lon = current[1] if current else 80.2707

        with st.form("monitoring_map_form"):

            col1, col2 = st.columns(2)

            with col1:
                latitude = st.number_input(
                    "Latitude",
                    min_value=-90.0,
                    max_value=90.0,
                    value=float(default_lat),
                    format="%.5f"
                )

            with col2:
                longitude = st.number_input(
                    "Longitude",
                    min_value=-180.0,
                    max_value=180.0,
                    value=float(default_lon),
                    format="%.5f"
                )

            show_map = st.form_submit_button(
                "🗺️ SHOW LOCATION",
                use_container_width=True
            )

        if show_map:
            st.session_state.map_coordinates = (
                latitude,
                longitude
            )

    if st.session_state.map_coordinates:

        map_lat, map_lon = st.session_state.map_coordinates

        result = st.session_state.analysis_result

        priority = "Pending Verification"

        if result:
            priority = result["severity_result"]["priority"]

        map_object = create_spill_map(
            map_lat,
            map_lon,
            priority
        )

        st.markdown("---")

        st_folium(
            map_object,
            width=None,
            height=520,
            key="full_monitoring_map"
        )

        a, b = st.columns(2)

        with a:
            metric_card("LATITUDE", map_lat, "Manually entered")

        with b:
            metric_card("LONGITUDE", map_lon, "Manually entered")

    else:
        st.info("Enter coordinates to display the map.")


# =========================================================
# ENVIRONMENTAL SUMMARY PAGE
# =========================================================

elif page == "🌱 Environmental Summary":

    section(
        "Environmental Screening Summary",
        "A preliminary summary based on the latest image analysis."
    )

    result = st.session_state.analysis_result

    if result is None:

        st.info("Analyse an image first to view the summary.")

    else:

        classification = result["classification"]
        area = result["area_result"]
        severity = result["severity_result"]
        candidates = result["detection_result"].get("candidates", [])

        c1, c2, c3 = st.columns(3)

        with c1:
            metric_card(
                "IMAGE CLASS",
                classification,
                "Reference similarity"
            )

        with c2:
            metric_card(
                "CANDIDATE COUNT",
                len(candidates),
                "Potential dark regions"
            )

        with c3:
            metric_card(
                "PIXEL COVERAGE",
                f'{area["coverage_percentage"]}%',
                "Estimated image coverage"
            )

        st.markdown("---")

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                section("Screening Priority")

                st.subheader(severity["priority"])

                st.write(severity.get("message", ""))

        with right:

            with st.container(border=True):

                section("Environmental Review")

                if classification == "OIL":

                    st.warning(
                        "The image was classified as OIL by the "
                        "reference similarity method. Independent "
                        "verification is still required."
                    )

                elif classification == "NO OIL":

                    st.success(
                        "The image was classified as NO OIL by the "
                        "reference similarity method."
                    )

                else:

                    st.info(
                        "The image requires further manual verification."
                    )

        st.markdown("---")

        section("Important Interpretation")

        st.markdown("""
        - This is a preliminary image-screening summary.
        - Candidate regions are not confirmed oil spills.
        - Pixel coverage is not a direct measurement of real-world spill area.
        - Environmental damage is not calculated by this prototype.
        - Field verification and reliable geospatial data are required
          for a real environmental assessment.
        """)


# =========================================================
# ANALYSIS HISTORY PAGE
# =========================================================

elif page == "📋 Analysis History":

    section(
        "Complete Analysis History",
        "Previously saved image analysis records."
    )

    try:

        records = get_history()

        if records:

            df = make_dataframe(records)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "⬇ Export History as CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="oceanguard_analysis_history.csv",
                mime="text/csv"
            )

        else:

            st.info("No analysis history available.")

    except Exception as error:

        st.error(f"Unable to load history: {error}")


# =========================================================
# PROJECT INFORMATION PAGE
# =========================================================

elif page == "ℹ️ Project Information":

    section(
        "About OceanGuard",
        "Oil Spill Detection and Monitoring System"
    )

    with st.container(border=True):

        st.markdown("## 🌊 OceanGuard")

        st.write(
            "OceanGuard is an academic software prototype designed "
            "for preliminary satellite image screening and candidate review."
        )

        st.markdown("### System Workflow")

        st.markdown("""
        1. Satellite image upload
        2. Image quality checking
        3. Dataset reference similarity classification
        4. Image preprocessing
        5. Dark-region candidate detection
        6. False detection screening
        7. Candidate pixel-area estimation
        8. Preliminary priority and alert generation
        9. Manual map display
        10. PDF report generation
        11. Analysis history and analytics
        """)

        st.markdown("### Technologies Used")

        st.markdown("""
        - Python
        - Streamlit
        - OpenCV
        - Pandas
        - Folium
        - SQLite
        - Pillow
        """)

        st.markdown("### Current System Limitations")

        st.markdown("""
        - Classification is based on reference-image similarity.
        - The current prototype does not use a trained ML model.
        - Dark-region candidates are not confirmed oil spills.
        - The available dataset is small.
        - Map coordinates are entered manually.
        - Shoreline distance is not calculated.
        - Environmental impact is not directly measured.
        """)


# =========================================================
# FOOTER
# =========================================================

show_html("""
<div class="footer">
    🌊 OCEANGUARD
    <br><br>
    OIL SPILL DETECTION & MONITORING SYSTEM
    <br>
    MARINE ENVIRONMENTAL INTELLIGENCE
    <br><br>
    Academic Software Prototype
</div>
""")
