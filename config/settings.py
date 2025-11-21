# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Keys - Use free alternatives or placeholders
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-your-free-api-key")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "your-groq-api-key")  # Free tier available
    
    # File upload settings
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    ALLOWED_EXTENSIONS = {
        'images': ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp'],
        'documents': ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'csv'],
        'medical': ['dcm', 'dicom']  # DICOM files
    }
    
    # Supported medical image types
    MEDICAL_IMAGE_TYPES = [
        'X-Ray', 'CT Scan', 'MRI', 'Ultrasound', 
        'PET Scan', 'Mammography', 'DICOM', 
        'Endoscopy', 'Pathology Slides'
    ]
    
    # Report sections
    REPORT_SECTIONS = [
        'Patient Information',
        'Clinical Findings',
        'Laboratory Results',
        'Imaging Results',
        'Diagnosis',
        'Recommendations',
        'Follow-up Plan'
    ]

settings = Settings()