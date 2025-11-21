# utils/file_handler.py
import os
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
import PyPDF2
from PIL import Image
import base64
import io
import tempfile
import sqlite3
from datetime import datetime
import hashlib
import json

class FileHandler:
    def __init__(self, upload_dir="uploads", db_path="medical_data.db"):
        self.upload_dir = upload_dir
        self.db_path = db_path
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "documents"), exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "images"), exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "excel"), exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "processed"), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for file metadata"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                file_type TEXT,
                document_type TEXT DEFAULT 'Unknown',
                patient_id TEXT DEFAULT 'unknown',
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed BOOLEAN DEFAULT FALSE,
                extracted_text TEXT,
                metadata TEXT,
                checksum TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patient_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE,
                name TEXT,
                age INTEGER,
                gender TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                clinical_case TEXT,
                clinical_notes TEXT,
                lab_data TEXT,
                image_findings TEXT,
                documents TEXT,
                document_types TEXT,
                analysis_result TEXT,
                report TEXT,
                summary TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def calculate_checksum(self, file_content):
        """Calculate MD5 checksum for file integrity"""
        return hashlib.md5(file_content).hexdigest()
    
    def save_uploaded_file(self, uploaded_file, folder="documents", patient_id="unknown"):
        """Save uploaded file and return the path with metadata"""
        if uploaded_file is not None:
            # Calculate checksum
            file_content = uploaded_file.getvalue()
            checksum = self.calculate_checksum(file_content)
            
            # Check if file already exists
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM uploaded_files WHERE checksum = ?", (checksum,))
            existing_file = cursor.fetchone()
            
            if existing_file:
                conn.close()
                return None, "File already exists"
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = uploaded_file.name.split('.')[-1].lower()
            unique_filename = f"{timestamp}_{checksum[:8]}.{file_extension}"
            
            file_path = os.path.join(self.upload_dir, folder, unique_filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # Extract text content
            extracted_text = self.extract_text_from_file(file_path)
            
            # Store metadata
            metadata = {
                "original_filename": uploaded_file.name,
                "content_type": uploaded_file.type,
                "size_mb": round(uploaded_file.size / (1024 * 1024), 2)
            }
            
            # Insert into database
            cursor.execute('''
                INSERT INTO uploaded_files 
                (filename, original_filename, file_path, file_size, file_type, 
                 patient_id, extracted_text, metadata, checksum)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                unique_filename,
                uploaded_file.name,
                file_path,
                uploaded_file.size,
                file_extension,
                patient_id,
                extracted_text,
                json.dumps(metadata),
                checksum
            ))
            
            conn.commit()
            conn.close()
            
            return file_path, "File saved successfully"
        return None, "No file provided"
    
    def read_pdf(self, file_path):
        """Read text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error reading PDF: {str(e)}")
        return text
    
    def read_docx(self, file_path):
        """Read text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            print(f"Error reading DOCX: {str(e)}")
            return ""
    
    def read_excel(self, file_path):
        """Read data from Excel file"""
        try:
            df = pd.read_excel(file_path)
            return df.to_string()
        except Exception as e:
            print(f"Error reading Excel: {str(e)}")
            return ""
    
    def read_csv(self, file_path):
        """Read data from CSV file"""
        try:
            df = pd.read_csv(file_path)
            return df.to_string()
        except Exception as e:
            print(f"Error reading CSV: {str(e)}")
            return ""
    
    def extract_text_from_file(self, file_path):
        """Extract text from various file types"""
        if file_path is None:
            return ""
        
        ext = file_path.lower().split('.')[-1]
        
        if ext == 'pdf':
            return self.read_pdf(file_path)
        elif ext in ['doc', 'docx']:
            return self.read_docx(file_path)
        elif ext in ['xls', 'xlsx']:
            return self.read_excel(file_path)
        elif ext == 'csv':
            return self.read_csv(file_path)
        else:
            # For other text files
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except:
                return "Could not read file content"
    
    def get_patient_files(self, patient_id):
        """Get all files for a specific patient"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM uploaded_files WHERE patient_id = ? ORDER BY upload_date DESC",
            (patient_id,)
        )
        files = cursor.fetchall()
        conn.close()
        return files
    
    def get_file_by_id(self, file_id):
        """Get file by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM uploaded_files WHERE id = ?", (file_id,))
        file_info = cursor.fetchone()
        conn.close()
        return file_info
    
    def update_document_type(self, file_id, document_type):
        """Update document type for a file"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE uploaded_files SET document_type = ? WHERE id = ?",
            (document_type, file_id)
        )
        conn.commit()
        conn.close()
    
    def mark_as_processed(self, file_id):
        """Mark file as processed"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE uploaded_files SET processed = TRUE WHERE id = ?",
            (file_id,)
        )
        conn.commit()
        conn.close()
    
    def save_patient_data(self, patient_id, name, age, gender):
        """Save or update patient data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO patient_data 
            (patient_id, name, age, gender, updated_date)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (patient_id, name, age, gender))
        
        conn.commit()
        conn.close()
    
    def save_analysis_result(self, patient_id, clinical_case, clinical_notes, 
                           lab_data, image_findings, documents, document_types,
                           analysis_result, report, summary):
        """Save analysis result to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO analysis_history 
            (patient_id, clinical_case, clinical_notes, lab_data, image_findings,
             documents, document_types, analysis_result, report, summary)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            patient_id, clinical_case, clinical_notes, lab_data, image_findings,
            documents, document_types, analysis_result, report, summary
        ))
        
        conn.commit()
        conn.close()
    
    def get_analysis_history(self, patient_id):
        """Get analysis history for a patient"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM analysis_history WHERE patient_id = ? ORDER BY analysis_date DESC",
            (patient_id,)
        )
        history = cursor.fetchall()
        conn.close()
        return history

class PatientManager:
    def __init__(self, db_path="medical_data.db"):
        self.db_path = db_path
    
    def create_patient(self, patient_id, name, age, gender):
        """Create a new patient record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO patient_data 
            (patient_id, name, age, gender)
            VALUES (?, ?, ?, ?)
        ''', (patient_id, name, age, gender))
        
        conn.commit()
        conn.close()
        return patient_id
    
    def get_patient_info(self, patient_id):
        """Get patient information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM patient_data WHERE patient_id = ?",
            (patient_id,)
        )
        patient_info = cursor.fetchone()
        conn.close()
        return patient_info