# app.py
import streamlit as st
import os
from utils.file_handler import FileHandler, PatientManager
from agents.diagnostic_agent import DiagnosticAgent
from config.settings import settings
import pandas as pd
from tempfile import NamedTemporaryFile
import sqlite3
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Medical Diagnostic Agent",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if 'clinical_case' not in st.session_state:
    st.session_state.clinical_case = ""
if 'clinical_notes' not in st.session_state:
    st.session_state.clinical_notes = ""
if 'lab_data' not in st.session_state:
    st.session_state.lab_data = ""
if 'image_findings' not in st.session_state:
    st.session_state.image_findings = ""
if 'documents' not in st.session_state:
    st.session_state.documents = ""
if 'document_types' not in st.session_state:
    st.session_state.document_types = {}
if 'uploaded_files_info' not in st.session_state:
    st.session_state.uploaded_files_info = []
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = None
if 'patient_id' not in st.session_state:
    st.session_state.patient_id = ""
if 'patient_name' not in st.session_state:
    st.session_state.patient_name = ""
if 'patient_age' not in st.session_state:
    st.session_state.patient_age = 30
if 'patient_gender' not in st.session_state:
    st.session_state.patient_gender = "Male"

def main():

    try:
        with open("static/css/style.css", "r") as f:
            css = f.read()
            st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("CSS file not found. Using default styling.")
    
    # Header
    st.markdown('<div class="header"><h1>📋 Clinical Diagnostic Agent</h1><p>Advanced medical data analysis & diagnostic assistance</p></div>', unsafe_allow_html=True)
    
    # Initialize components
    file_handler = FileHandler()
    patient_manager = PatientManager()
    diagnostic_agent = DiagnosticAgent(api_key=settings.OPENAI_API_KEY)
    
    # Patient Information Section
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header-pink"><span class="icon-doc">👤</span> Patient Information</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        patient_id = st.text_input("Patient ID", value=st.session_state.patient_id, key="patient_id_input")
        st.session_state.patient_id = patient_id
    
    with col2:
        patient_name = st.text_input("Patient Name", value=st.session_state.patient_name, key="patient_name_input")
        st.session_state.patient_name = patient_name
    
    with col3:
        patient_age = st.number_input("Age", min_value=0, max_value=150, value=st.session_state.patient_age, key="patient_age_input")
        st.session_state.patient_age = patient_age
    
    with col4:
        patient_gender = st.selectbox("Gender", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(st.session_state.patient_gender), key="patient_gender_input")
        st.session_state.patient_gender = patient_gender
    
    # Save patient info to database
    if patient_id and patient_name:
        patient_manager.create_patient(patient_id, patient_name, patient_age, patient_gender)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Main container
    st.markdown('<div class="main-container">', unsafe_allow_html=True)
    
    # Clinical Input Section (Top row - left)
    st.markdown('<div class="section-container">', unsafe_allow_html=True)
    
    # Left column - Clinical Input
    with st.container():
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header-pink"><span class="icon-doc">📄</span> Clinical Input</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="section-title"><span class="icon-doc">💬</span> Clinical Case Description</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-description">Provide the main clinical case information, symptoms, and patient history</div>', unsafe_allow_html=True)
            clinical_case = st.text_area(
                "Enter clinical case details, patient symptoms, medical history, chief complaint, etc...",
                value=st.session_state.clinical_case,
                height=200,
                key="clinical_case_input"
            )
            st.session_state.clinical_case = clinical_case
        
        with col2:
            st.markdown('<div class="section-title"><span class="icon-message">📝</span> Clinical Messages/Notes</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-description">Additional clinical notes, nursing observations, or physician messages</div>', unsafe_allow_html=True)
            clinical_notes = st.text_area(
                "Enter clinical messages, nursing notes, physician observations...",
                value=st.session_state.clinical_notes,
                height=200,
                key="clinical_notes_input"
            )
            st.session_state.clinical_notes = clinical_notes
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Right column - Diagnostic Results (will be filled after analysis)
    with st.container():
        pass
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Second row - Clinical Documents and Lab Results
    st.markdown('<div class="section-container">', unsafe_allow_html=True)
    
    # Left column - Clinical Documents
    with st.container():
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header"><span class="icon-doc">📁</span> Clinical Documents</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-description">Upload PDF documents and medical images, or enter clinical text manually</div>', unsafe_allow_html=True)
        
        # Upload box
        st.markdown('<div class="upload-box">', unsafe_allow_html=True)
        st.markdown('<div class="upload-box-header"><span class="icon-upload">📤</span> Upload Clinical Documents</div>', unsafe_allow_html=True)
        st.markdown('<div class="upload-box-description">PDF, JPG, PNG, GIF, BMP, TIFF, WebP</div>', unsafe_allow_html=True)
        
        # Document upload button
        uploaded_docs = st.file_uploader(
            "Upload Clinical Documents",
            type=['pdf', 'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp'],
            accept_multiple_files=True,
            key="doc_upload"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Supported document types
        st.markdown('<div class="supported-types-box">', unsafe_allow_html=True)
        st.markdown('<div class="supported-types-title">Supported Document Types:</div>', unsafe_allow_html=True)
        doc_types = [
            ("Lab Reports", "🧪"),
            ("Discharge Summaries", "📋"),
            ("Consultation Notes", "📝"),
            ("Imaging Reports", "🖼️"),
            ("Pathology Reports", "🔬"),
            ("Operative Reports", "🩺")
        ]
        
        st.markdown('<div class="supported-types-grid">', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, (doc_type, icon) in enumerate(doc_types):
            with cols[i % 2]:
                st.markdown(f'<div class="supported-type-item"><span class="supported-type-icon">{icon}</span> {doc_type}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Handle uploaded documents with saving
        if uploaded_docs:
            st.markdown('<div class="uploaded-documents-title">Uploaded Documents:</div>', unsafe_allow_html=True)
            
            for i, doc in enumerate(uploaded_docs):
                # Save file to system and database
                file_path, message = file_handler.save_uploaded_file(
                    doc, 
                    folder="documents", 
                    patient_id=st.session_state.patient_id or "unknown"
                )
                
                if file_path:
                    st.markdown('<div class="file-item">', unsafe_allow_html=True)
                    
                    # File info
                    st.markdown('<div class="file-info">', unsafe_allow_html=True)
                    st.markdown(f'<span class="file-icon">📄</span>', unsafe_allow_html=True)
                    st.markdown(f'<span class="file-name">{doc.name}</span>', unsafe_allow_html=True)
                    st.markdown(f'<span class="file-size">{round(doc.size / 1024, 2)} KB • Document</span>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # File actions
                    st.markdown('<div class="file-actions">', unsafe_allow_html=True)
                    
                    # Document type dropdown
                    doc_type_options = [
                        "Lab Report", "Discharge Summary", "Consultation Note",
                        "Imaging Report", "Pathology Report", "Operative Report"
                    ]
                    
                    selected_type = st.selectbox(
                        "",
                        options=doc_type_options,
                        index=0,
                        key=f"doc_type_{i}",
                        label_visibility="collapsed"
                    )
                    
                    # Update document type in database
                    conn = sqlite3.connect(file_handler.db_path)
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT id FROM uploaded_files WHERE original_filename = ? AND patient_id = ?",
                        (doc.name, st.session_state.patient_id or "unknown")
                    )
                    file_record = cursor.fetchone()
                    if file_record:
                        file_handler.update_document_type(file_record[0], selected_type)
                    conn.close()
                    
                    # Process button
                    if st.button("🔄 Process", key=f"process_{i}"):
                        # Extract text and add to documents
                        content = file_handler.extract_text_from_file(file_path)
                        st.session_state.documents += f"\n\n--- {doc.name} ({selected_type}) ---\n{content}"
                        st.success(f"✅ Processed {doc.name}")
                        
                        # Mark as processed in database
                        if file_record:
                            file_handler.mark_as_processed(file_record[0])
                    
                    # Remove button
                    if st.button("❌", key=f"remove_{i}"):
                        # Remove from file system and database
                        if os.path.exists(file_path):
                            os.remove(file_path)
                        st.rerun()
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
        
        # Manual text entry
        st.markdown('<div class="manual-entry-title">Manual Text Entry</div>', unsafe_allow_html=True)
        st.markdown('<div class="manual-entry-description">Paste clinical documents, lab reports, imaging reports, pathology reports...</div>', unsafe_allow_html=True)
        manual_doc_text = st.text_area(
            "",
            value=st.session_state.documents,
            height=150,
            key="manual_doc_input"
        )
        st.session_state.documents = manual_doc_text
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Right column - Lab Results/Excel Data
    with st.container():
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-header"><span class="icon-excel">📊</span> Lab Results/Excel Data</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-description">Upload Excel files or enter laboratory values, vital signs, or structured clinical data</div>', unsafe_allow_html=True)
        
        # Upload box
        st.markdown('<div class="upload-box">', unsafe_allow_html=True)
        st.markdown('<div class="upload-box-header"><span class="icon-upload">📤</span> Upload Excel Files</div>', unsafe_allow_html=True)
        st.markdown('<div class="upload-box-description">.xlsx, .xls files only</div>', unsafe_allow_html=True)
        
        # Excel upload button
        uploaded_excel = st.file_uploader(
            "Upload Clinical Excel Files",
            type=['xlsx', 'xls', 'csv'],
            key="excel_upload"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Manual data entry
        st.markdown('<div class="manual-entry-title">Manual Data Entry</div>', unsafe_allow_html=True)
        st.markdown('<div class="manual-entry-description">Enter lab values, vital signs, or Excel data in CSV format...</div>', unsafe_allow_html=True)
        manual_lab_data = st.text_area(
            "",
            value=st.session_state.lab_data,
            height=150,
            key="manual_lab_input"
        )
        st.session_state.lab_data = manual_lab_data
        
        # Process uploaded Excel files
        if uploaded_excel:
            # Save Excel file to system and database
            file_path, message = file_handler.save_uploaded_file(
                uploaded_excel, 
                folder="excel", 
                patient_id=st.session_state.patient_id or "unknown"
            )
            
            if file_path:
                with st.spinner("Processing Excel data..."):
                    if uploaded_excel.name.endswith('.csv'):
                        df = pd.read_csv(file_path)
                    else:
                        df = pd.read_excel(file_path)
                    excel_content = df.to_string()
                    st.session_state.lab_data = excel_content + "\n" + manual_lab_data
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Medical Image Analysis Section
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header"><span class="icon-image">🖼️</span> Medical Image Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Upload medical images (DICOM, X-rays, CT, MRI, ultrasound) or describe findings from medical images</div>', unsafe_allow_html=True)
    
    # Upload box
    st.markdown('<div class="upload-box">', unsafe_allow_html=True)
    st.markdown('<div class="upload-box-header"><span class="icon-upload">📤</span> Upload Medical Images</div>', unsafe_allow_html=True)
    st.markdown('<div class="upload-box-description">DICOM, JPG, PNG, NIfTI, etc.</div>', unsafe_allow_html=True)
    
    # Image upload button
    uploaded_images = st.file_uploader(
        "Upload Medical Images",
        type=['dcm', 'dicom', 'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp'],
        accept_multiple_files=True,
        key="image_upload"
    )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Supported image types
    st.markdown('<div class="supported-types-box">', unsafe_allow_html=True)
    st.markdown('<div class="supported-types-title">Supported Medical Imaging Types:</div>', unsafe_allow_html=True)
    image_types = [
        ("X-Ray", "📷"),
        ("Ultrasound", "🔊"),
        ("DICOM", "💾"),
        ("CT Scan", "🧠"),
        ("PET Scan", "☢️"),
        ("MRI", "🧲"),
        ("Mammography", "❤️"),
        ("Endoscopy", "🔍"),
        ("Pathology Slides", "🔬")
    ]
    
    st.markdown('<div class="supported-types-grid">', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, (img_type, icon) in enumerate(image_types):
        with cols[i % 3]:
            st.markdown(f'<div class="supported-type-item"><span class="supported-type-icon">{icon}</span> {img_type}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Manual image description entry
    st.markdown('<div class="manual-entry-title">Manual Image Description Entry</div>', unsafe_allow_html=True)
    st.markdown('<div class="manual-entry-description">Describe medical image findings, radiology reports, or imaging observations...</div>', unsafe_allow_html=True)
    image_description = st.text_area(
        "",
        value=st.session_state.image_findings,
        height=150,
        key="image_desc_input"
    )
    st.session_state.image_findings = image_description
    
    # Process uploaded images
    if uploaded_images:
        image_content = ""
        for img in uploaded_images:
            # Save image to system and database
            file_path, message = file_handler.save_uploaded_file(
                img, 
                folder="images", 
                patient_id=st.session_state.patient_id or "unknown"
            )
            
            image_content += f"\n\n--- {img.name} ---\nUploaded medical image"
            if img.name.endswith(('.jpg', '.jpeg', '.png')):
                st.image(img, caption=f"Medical Image: {img.name}", use_column_width=True)
        st.session_state.image_findings = image_content + "\n" + image_description
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Action Buttons
    st.markdown('<div class="action-buttons">', unsafe_allow_html=True)
    
    if st.button("🩺 Analyze Clinical Case", key="analyze_btn", help="Click to analyze all patient data"):
        with st.spinner("Analyzing clinical case..."):
            # Build document types string for the agent
            document_types_str = ""
            if uploaded_docs:
                for i, doc in enumerate(uploaded_docs):
                    selected_type = st.session_state.get(f"doc_type_{i}", "Lab Report")
                    document_types_str += f"{doc.name}: {selected_type}\n"
            
            results = diagnostic_agent.analyze_case(
                clinical_case=st.session_state.clinical_case,
                clinical_notes=st.session_state.clinical_notes,
                lab_data=st.session_state.lab_data,
                image_findings=st.session_state.image_findings,
                documents=st.session_state.documents,
                document_types=document_types_str
            )
            st.session_state.analysis_results = results
            
            # Save analysis to database
            if st.session_state.patient_id:
                file_handler.save_analysis_result(
                    patient_id=st.session_state.patient_id,
                    clinical_case=st.session_state.clinical_case,
                    clinical_notes=st.session_state.clinical_notes,
                    lab_data=st.session_state.lab_data,
                    image_findings=st.session_state.image_findings,
                    documents=st.session_state.documents,
                    document_types=document_types_str,
                    analysis_result=results.get("diagnostic_analysis", ""),
                    report=results.get("formatted_report", ""),
                    summary=results.get("summary", "")
                )
            
            # Show results
            if "error" in results:
                st.error(f"❌ Analysis Error: {results['error']}")
            else:
                st.success("✅ Analysis Complete!")
                
                # Diagnostic Results Section
                st.markdown('<div class="diagnostic-results-section">', unsafe_allow_html=True)
                st.markdown('<div class="section-header-blue"><span class="icon-message">📈</span> Diagnostic Results</div>', unsafe_allow_html=True)
                
                # Show summary first
                st.markdown('**📌 Summary**')
                st.info(results["summary"])
                
                # Show full diagnostic analysis
                st.markdown('**🔍 Detailed Diagnostic Analysis**')
                st.markdown(results["diagnostic_analysis"])
                
                # Show formatted report
                st.markdown('**📄 Formatted Medical Report**')
                st.markdown(results["formatted_report"])
                
                # Download buttons
                st.download_button(
                    label="📥 Download Full Report",
                    data=results["formatted_report"],
                    file_name=f"medical_report_{st.session_state.patient_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain"
                )
                
                st.markdown('</div>', unsafe_allow_html=True)
    
    if st.button("🗑️ Clear All", key="clear_btn", help="Clear all inputs and results"):
        st.session_state.clinical_case = ""
        st.session_state.clinical_notes = ""
        st.session_state.lab_data = ""
        st.session_state.image_findings = ""
        st.session_state.documents = ""
        st.session_state.document_types = {}
        st.session_state.uploaded_files_info = []
        st.session_state.analysis_results = None
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()