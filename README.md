# 🌊 Oil Spill Detection & Monitoring System

### A Python-Based Satellite Image Analysis Platform

## 1. Project Overview

The **Oil Spill Detection & Monitoring System** is a Python-based software application designed to analyse Sentinel-1 Synthetic Aperture Radar (SAR) satellite images and identify potential oil spill regions in marine environments.

The system uses digital image processing techniques to analyse satellite imagery, highlight suspicious dark regions, reduce possible false detections, estimate the affected area, and present analysis results through an interactive interface.

The platform aims to support environmental monitoring and provide useful information for further investigation of suspected marine oil spills.

## 2. Problem Statement

Oil spills in marine environments can cause serious damage to marine ecosystems and coastal resources.

Identifying and monitoring suspected oil spills using satellite imagery can be challenging because natural ocean conditions may produce patterns that resemble oil slicks.

This project aims to develop a software-based solution that analyses satellite images, highlights potential oil spill regions, and provides useful information for environmental assessment.

## 3. Project Objectives

- Analyse Sentinel-1 SAR satellite images.
- Improve image quality through preprocessing.
- Identify potential oil spill regions using image processing.
- Reduce false detections caused by similar-looking ocean features.
- Estimate the approximate area of suspected regions.
- Categorise detected regions based on project-defined severity indicators.
- Display suspected regions using geographic mapping.
- Generate downloadable analysis reports.
- Maintain a history of previous analyses.

## 4. Key Features

1. Satellite Image Upload
2. Image Preprocessing
3. Image Quality Validation
4. Potential Oil Spill Detection
5. False Detection Reduction
6. Spill Area Estimation
7. Severity Analysis
8. Geographic Mapping
9. Alert and Notification System
10. Report Generation and Analysis History

## 5. Project Workflow

1. Upload a Sentinel-1 SAR satellite image.
2. Validate the uploaded image and its properties.
3. Preprocess the image to improve analysis quality.
4. Identify suspicious regions using image processing techniques.
5. Apply additional checks to reduce false detections.
6. Estimate the approximate area of identified regions.
7. Categorise the suspected region based on predefined indicators.
8. Display the results on a geographic map when location information is available.
9. Generate an analysis report.
10. Save the analysis in the application history.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Web application interface |
| OpenCV | Image processing |
| NumPy | Numerical operations |
| Rasterio | Geospatial raster image handling |
| Folium | Interactive mapping |
| SQLite | Analysis history storage |
| ReportLab | PDF report generation |
| Matplotlib | Image and result visualisation |

## 7. System Modules

- **Image Upload:** Accepts satellite images for analysis.
- **Preprocessing:** Performs image enhancement and noise reduction.
- **Quality Validation:** Checks image properties and suitability for analysis.
- **Detection:** Identifies potential oil spill regions.
- **False Detection Reduction:** Applies additional checks to distinguish suspicious regions from similar ocean features.
- **Area Estimation:** Calculates the approximate area of identified regions when geospatial information is available.
- **Severity Analysis:** Assigns project-defined severity categories.
- **Geographic Mapping:** Displays georeferenced analysis results on a map.
- **Alert System:** Provides notifications based on analysis results.
- **Report and History:** Generates PDF reports and stores previous analyses.

## 8. Expected Outcomes

- A working satellite image analysis application.
- Visual highlighting of potential oil spill regions.
- Approximate affected-area estimation.
- Severity categorisation based on predefined indicators.
- Geographic visualisation where geospatial data is available.
- Downloadable PDF analysis reports.
- Stored analysis history.

## 9. Project Limitations

- The system identifies potential oil spill regions; it does not independently confirm an actual oil spill.
- Natural ocean conditions may create false detections.
- Detection performance depends on satellite image quality and suitability.
- Accurate area estimation and geographic mapping require appropriate geospatial information.
- Results should be verified using additional evidence before real-world response decisions.

## 10. Future Enhancements

- Integration with regularly updated satellite imagery.
- Support for additional satellite image sources.
- Improved detection and classification methods.
- Advanced geospatial analysis.
- Multi-location monitoring.
- Enhanced alert and reporting capabilities.

## 11. Project Status

**Status:** Planning and Development

This project is currently under development.

## 12. Project Team

**Team Leader**
- Pavithra K

**Team Members**
- Mashima D
- Baladeepika A

**Project Guide**
- Mrs. Vijayalakshmi

**Institution**
- Anna University Regional Campus, Madurai
---

**Developed as an academic project using Python and geospatial image processing technologies.**


