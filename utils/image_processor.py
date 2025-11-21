# utils/image_processor.py
import cv2
import numpy as np
from PIL import Image
import pydicom
import io

class MedicalImageProcessor:
    def __init__(self):
        pass
    
    def process_dicom(self, file_path):
        """Process DICOM medical images"""
        try:
            dicom_data = pydicom.dcmread(file_path)
            pixel_array = dicom_data.pixel_array
            
            # Convert to PIL Image
            image = Image.fromarray(pixel_array)
            return {
                'image': image,
                'metadata': dicom_data,
                'pixel_array': pixel_array
            }
        except Exception as e:
            return {'error': str(e)}
    
    def enhance_image(self, image_path):
        """Enhance medical images for better analysis"""
        image = cv2.imread(image_path)
        
        # Apply histogram equalization
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        enhanced = cv2.equalizeHist(gray)
        
        return enhanced
    
    def detect_anomalies(self, image_path):
        """Basic anomaly detection in medical images"""
        # This is a simplified version - in practice, you'd use ML models
        image = cv2.imread(image_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Simple thresholding for demonstration
        _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        return len(contours) > 0  # Simple detection