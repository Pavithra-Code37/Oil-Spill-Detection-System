
import streamlit as st
import streamlit.components.v1 as components

from modules.image_upload import save_uploaded_image
from modules.quality_check import check_image_quality
from modules.preprocessing import preprocess_image
from modules.detection import detect_oil_spill
from modules.false_detection import review_candidates
from modules.reports import generate_report

st.set_page_config(
    page_title="Oil Spill Detection System",
    page_icon="🌊",
    layout="wide"
)

st.title("🌊 Oil Spill Detection & Monitoring System")
st.write("Satellite Image Based Candidate Screening")
st.warning("Results are potential candidates, not confirmed oil spills.")

uploaded_file = st.file_uploader(
    "Upload Satellite Image",
    type=["tif", "tiff", "png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    try:
        image_path = save_uploaded_image(uploaded_file)

        valid, message = check_image_quality(image_path)

        if not valid:
            st.error(message)
            st.stop()

        st.success(message)

        processed_data = preprocess_image(image_path)
        processed_image = processed_data["image"]

        st.subheader("1. Preprocessed Image")
        st.image(processed_image, use_container_width=True)

        detection = detect_oil_spill(processed_image)

        st.subheader("2. Candidate Detection")
        st.metric("Candidate Regions", detection["candidate_count"])
        st.image(detection["mask"], use_container_width=True)

        reviewed = review_candidates(
            detection["candidates"],
            processed_image.shape
        )

        st.subheader("3. False Detection Screening")
        st.write(reviewed)

        st.info(
            "Geographic area estimation and mapping are temporarily "
            "unavailable because the geospatial library is blocked."
        )

        report_data = {
            "Candidate Count": detection["candidate_count"],
            "Image Width": processed_data["width"],
            "Image Height": processed_data["height"],
            "Screening Results": str(reviewed),
            "Status": "Potential candidates requiring verification"
        }

        st.subheader("4. PDF Report")

        if st.button("Generate PDF Report"):
            report_path = generate_report(report_data)

            with open(report_path, "rb") as file:
                st.download_button(
                    "Download Report",
                    data=file,
                    file_name="oil_spill_report.pdf",
                    mime="application/pdf"
                )

    except Exception as error:
        st.error(f"Analysis failed: {error}")
else:
    st.info("Upload an image to begin analysis.")
