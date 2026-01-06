#!/usr/bin/env python3
"""
DETECTIFY - OCR Module
Extract text from medicine packets and currency using Tesseract OCR
"""

import cv2
import numpy as np
import pytesseract
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class OCRResult:
    """OCR extraction result"""
    text: str
    confidence: float
    language: str
    details: Dict

class MedicineOCR:
    """Extract text from medicine packets"""
    
    # Known medicine keywords
    MEDICATION_KEYWORDS = {
        'aspirin': ['aspirin', 'asa'],
        'paracetamol': ['paracetamol', 'acetaminophen', 'tylenol', 'crocin'],
        'ibuprofen': ['ibuprofen', 'brufen', 'combiflam'],
        'amoxicillin': ['amoxicillin', 'augmentin'],
        'omeprazole': ['omeprazole', 'prilosec', 'nexium'],
        'metformin': ['metformin', 'glucophage', 'diabex'],
        'lisinopril': ['lisinopril', 'prinivil', 'zestril'],
        'vitamin': ['vitamin', 'vitaminD', 'vitamin d', 'multivitamin'],
    }
    
    # Dosage patterns
    DOSAGE_PATTERN = r'(\d+)\s*(mg|mcg|g|iu|ml|%)'
    
    def __init__(self):
        self.language = 'eng'
        try:
            # Test if tesseract is installed
            pytesseract.get_tesseract_version()
        except Exception as e:
            print(f"⚠️  Tesseract not found. Install from: https://github.com/UB-Mannheim/tesseract/wiki")
            self.available = False
        else:
            self.available = True
    
    def extract_text(self, image_data: bytes) -> Optional[OCRResult]:
        """Extract text from medicine packet image"""
        if not self.available:
            return None
        
        try:
            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Preprocess image for OCR
            img_processed = self._preprocess_image(img)
            
            # Extract text
            config = f'--psm 6 -l {self.language}'
            extracted_text = pytesseract.image_to_string(img_processed, config=config)
            data = pytesseract.image_to_data(img_processed, output_type=pytesseract.Output.DICT)
            
            # Calculate confidence
            confidences = [int(conf) for conf in data['confidence'] if int(conf) > 0]
            avg_confidence = np.mean(confidences) / 100 if confidences else 0
            
            # Parse extracted data
            parsed = self._parse_medicine_info(extracted_text)
            
            return OCRResult(
                text=extracted_text.strip(),
                confidence=avg_confidence,
                language=self.language,
                details=parsed
            )
        
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return None
    
    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR"""
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Increase contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced, None, h=10, templateWindowSize=7, searchWindowSize=21)
        
        # Threshold
        _, thresh = cv2.threshold(denoised, 150, 255, cv2.THRESH_BINARY)
        
        # Dilation and erosion
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        return processed
    
    def _parse_medicine_info(self, text: str) -> Dict:
        """Parse extracted medicine information"""
        info = {
            'medication_name': None,
            'dosage': None,
            'quantity': None,
            'manufacturer': None,
            'batch': None,
            'expiry': None,
        }
        
        lines = text.split('\n')
        text_lower = text.lower()
        
        # Extract medication name
        for med_name, keywords in self.MEDICATION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    info['medication_name'] = med_name.title()
                    break
        
        # Extract dosage
        dosage_matches = re.findall(self.DOSAGE_PATTERN, text, re.IGNORECASE)
        if dosage_matches:
            info['dosage'] = f"{dosage_matches[0][0]} {dosage_matches[0][1]}"
        
        # Extract batch number (common pattern: Batch/Lot followed by alphanumeric)
        batch_pattern = r'(?:batch|lot|b\.?no\.?|batch\s*no\.?)\s*[:=]?\s*([A-Z0-9]+)'
        batch_match = re.search(batch_pattern, text, re.IGNORECASE)
        if batch_match:
            info['batch'] = batch_match.group(1)
        
        # Extract expiry date (common patterns: EXP, Exp Date, Valid Till, etc.)
        expiry_pattern = r'(?:exp|expiry|exp\.\s*date|valid\s*till|mfg|mfg\.\s*date)\s*[:=]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        expiry_match = re.search(expiry_pattern, text, re.IGNORECASE)
        if expiry_match:
            info['expiry'] = expiry_match.group(1)
        
        # Extract manufacturer
        manufacturer_pattern = r'(?:mfg\.?|manufactured by|made by|produced by)\s*[:=]?\s*([A-Z][A-Za-z\s]+)'
        manufacturer_match = re.search(manufacturer_pattern, text, re.IGNORECASE)
        if manufacturer_match:
            info['manufacturer'] = manufacturer_match.group(1).strip()
        
        return info


class CurrencyOCR:
    """Extract text from currency notes"""
    
    # Currency denomination patterns
    DENOMINATION_PATTERNS = {
        '50': [r'\b50\b', r'fifty', r'₹50'],
        '100': [r'\b100\b', r'hundred', r'₹100'],
        '200': [r'\b200\b', r'two hundred', r'₹200'],
        '500': [r'\b500\b', r'five hundred', r'₹500'],
        '2000': [r'\b2000\b', r'two thousand', r'₹2000'],
    }
    
    # Government of India text patterns
    GOI_PATTERNS = [
        r'government of india',
        r'reserve bank of india',
        r'rbi',
        r'भारत',  # India in Hindi
        r'रिज़र्व',  # Reserve in Hindi
    ]
    
    def __init__(self):
        self.language = 'eng'
        try:
            pytesseract.get_tesseract_version()
        except Exception as e:
            print(f"⚠️  Tesseract not found. Install from: https://github.com/UB-Mannheim/tesseract/wiki")
            self.available = False
        else:
            self.available = True
    
    def extract_text(self, image_data: bytes) -> Optional[OCRResult]:
        """Extract text from currency note"""
        if not self.available:
            return None
        
        try:
            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Preprocess image
            img_processed = self._preprocess_image(img)
            
            # Extract text (English and Hindi)
            config_eng = '--psm 6 -l eng'
            config_hin = '--psm 6 -l hin'
            
            text_eng = pytesseract.image_to_string(img_processed, config=config_eng)
            text_hin = pytesseract.image_to_string(img_processed, config=config_hin)
            combined_text = text_eng + ' ' + text_hin
            
            # Get confidence scores
            data = pytesseract.image_to_data(img_processed, output_type=pytesseract.Output.DICT, config=config_eng)
            confidences = [int(conf) for conf in data['confidence'] if int(conf) > 0]
            avg_confidence = np.mean(confidences) / 100 if confidences else 0
            
            # Parse denomination
            parsed = self._parse_currency_info(combined_text)
            
            return OCRResult(
                text=combined_text.strip(),
                confidence=avg_confidence,
                language='eng+hin',
                details=parsed
            )
        
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return None
    
    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess currency note for OCR"""
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Bilateral filter to preserve edges
        bilateral = cv2.bilateralFilter(gray, 9, 75, 75)
        
        # Increase contrast
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(bilateral)
        
        # Adaptive threshold
        thresh = cv2.adaptiveThreshold(enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                       cv2.THRESH_BINARY, 11, 2)
        
        # Dilation to connect broken characters
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        processed = cv2.dilate(thresh, kernel, iterations=1)
        
        return processed
    
    def _parse_currency_info(self, text: str) -> Dict:
        """Parse extracted currency information"""
        info = {
            'denomination': None,
            'is_valid': False,
            'text_found': [],
        }
        
        text_lower = text.lower()
        
        # Check if Government of India text is present
        for pattern in self.GOI_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                info['is_valid'] = True
                break
        
        # Extract denomination
        for denom, patterns in self.DENOMINATION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    info['denomination'] = int(denom)
                    info['text_found'].append(denom)
                    break
        
        return info


class HybridOCRDetector:
    """Combine ML model predictions with OCR for better accuracy"""
    
    def __init__(self):
        self.med_ocr = MedicineOCR()
        self.curr_ocr = CurrencyOCR()
    
    def detect_medicine_with_ocr(self, image_data: bytes, ml_prediction: Dict = None) -> Dict:
        """Detect medicine using both ML and OCR"""
        result = {
            'ml_result': ml_prediction,
            'ocr_result': None,
            'combined_result': ml_prediction,
            'confidence_ml': 0,
            'confidence_ocr': 0,
            'final_confidence': 0,
        }
        
        # Try OCR
        ocr_result = self.med_ocr.extract_text(image_data)
        
        if ocr_result and ocr_result.details['medication_name']:
            result['ocr_result'] = ocr_result.details
            result['confidence_ocr'] = ocr_result.confidence
            
            # If OCR found medication info, prioritize it
            if ocr_result.confidence > 0.7:
                result['combined_result'] = {
                    'medication': ocr_result.details['medication_name'],
                    'dosage': ocr_result.details['dosage'] or 'Standard dosage',
                    'confidence': ocr_result.confidence,
                    'source': 'OCR'
                }
        
        # Combine with ML result if available
        if ml_prediction:
            result['confidence_ml'] = ml_prediction.get('confidence', 0)
            if ocr_result and ocr_result.confidence > 0.6:
                # Average ML and OCR confidences
                result['final_confidence'] = (result['confidence_ml'] + result['confidence_ocr']) / 2
            else:
                result['final_confidence'] = result['confidence_ml']
        else:
            result['final_confidence'] = result['confidence_ocr']
        
        return result
    
    def detect_currency_with_ocr(self, image_data: bytes, ml_prediction: Dict = None) -> Dict:
        """Detect currency using both ML and OCR"""
        result = {
            'ml_result': ml_prediction,
            'ocr_result': None,
            'combined_result': ml_prediction,
            'confidence_ml': 0,
            'confidence_ocr': 0,
            'final_confidence': 0,
            'is_valid_currency': False,
        }
        
        # Try OCR
        ocr_result = self.curr_ocr.extract_text(image_data)
        
        if ocr_result:
            result['ocr_result'] = ocr_result.details
            result['confidence_ocr'] = ocr_result.confidence
            result['is_valid_currency'] = ocr_result.details.get('is_valid', False)
            
            # If OCR found denomination, prioritize it
            if ocr_result.details['denomination']:
                result['combined_result'] = {
                    'denomination': ocr_result.details['denomination'],
                    'symbol': f"₹{ocr_result.details['denomination']}",
                    'confidence': ocr_result.confidence,
                    'source': 'OCR'
                }
        
        # Combine with ML result if available
        if ml_prediction:
            result['confidence_ml'] = ml_prediction.get('confidence', 0)
            if ocr_result and ocr_result.details['denomination'] and ocr_result.confidence > 0.6:
                # Average ML and OCR confidences
                result['final_confidence'] = (result['confidence_ml'] + result['confidence_ocr']) / 2
            else:
                result['final_confidence'] = result['confidence_ml']
        else:
            result['final_confidence'] = result['confidence_ocr']
        
        return result


# Global OCR instance (lazy loaded)
_hybrid_ocr = None

def get_hybrid_ocr_detector():
    """Get or create hybrid OCR detector"""
    global _hybrid_ocr
    if _hybrid_ocr is None:
        _hybrid_ocr = HybridOCRDetector()
    return _hybrid_ocr
