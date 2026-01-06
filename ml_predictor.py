#!/usr/bin/env python3
"""
DETECTIFY - ML Model Integration Helper (Lightweight Version)
Provides functions to use trained models for inference
"""

import os
import json
import numpy as np
import cv2
import pickle
from pathlib import Path
from typing import Optional, Dict

class MedicationPredictor:
    """Use trained medication model for predictions"""
    
    def __init__(self, model_path='models/medication_model.pkl', 
                 classes_path='models/medication_classes.json', enable_ocr=True):
        self.model = None
        self.classes = None
        self.model_path = model_path
        self.classes_path = classes_path
        self.ready = False
        self.ocr = None
        self.enable_ocr = enable_ocr
        
        if enable_ocr:
            try:
                from ocr_module import MedicineOCR
                self.ocr = MedicineOCR()
            except ImportError:
                pass
        
        self._load_model()
    
    def extract_features(self, image_data):
        """Extract features from image"""
        try:
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return None
            
            img = cv2.resize(img, (224, 224))
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            features = []
            
            # Color histograms
            for channel in range(3):
                hist = cv2.calcHist([img], [channel], None, [32], [0, 256])
                features.extend(hist.flatten()[:16])
            
            # HSV histograms
            for channel in range(3):
                hist = cv2.calcHist([hsv], [channel], None, [32], [0, 256])
                features.extend(hist.flatten()[:16])
            
            # Edge features
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            features.append(np.mean(edges))
            features.append(np.std(edges))
            
            # Shape features
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours:
                largest = max(contours, key=cv2.contourArea)
                area = cv2.contourArea(largest)
                perimeter = cv2.arcLength(largest, True)
                circularity = 4 * np.pi * area / (perimeter ** 2) if perimeter > 0 else 0
                features.append(circularity)
            else:
                features.append(0)
            
            return np.array(features).reshape(1, -1)
        except Exception as e:
            return None
    
    def _load_model(self):
        """Load trained model and classes"""
        try:
            if not os.path.exists(self.model_path):
                return
            
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            
            with open(self.classes_path, 'r') as f:
                self.classes = json.load(f)
            
            self.ready = True
            print(f"✓ Medication model loaded ({len(self.classes)} classes)")
        except Exception as e:
            pass
    
    def predict(self, image_data, confidence_threshold=0.6, use_ocr=True) -> Optional[Dict]:
        """Predict medication from image with optional OCR"""
        if not self.ready:
            return None
        
        try:
            features = self.extract_features(image_data)
            if features is None:
                return None
            
            class_id = self.model.predict(features)[0]
            confidence = float(self.model.predict_proba(features)[0].max())
            
            if confidence < confidence_threshold:
                return {
                    'success': False,
                    'result': 'Low confidence. Please try with a clearer image.',
                    'confidence': confidence,
                    'source': 'ML'
                }
            
            med_info = self.classes[str(class_id)]
            
            return {
                'success': True,
                'result': f"Detected: {med_info['name']} - {med_info['dosage']}",
                'medication': med_info['name'],
                'dosage': med_info['dosage'],
                'confidence': confidence,
                'source': 'ML'
            }
        except Exception as e:
            return None


class CurrencyPredictor:
    """Use trained currency model for predictions"""
    
    def __init__(self, model_path='models/currency_model.pkl',
                 classes_path='models/currency_classes.json', enable_ocr=True):
        self.model = None
        self.classes = None
        self.model_path = model_path
        self.classes_path = classes_path
        self.ready = False
        self.ocr = None
        self.enable_ocr = enable_ocr
        
        if enable_ocr:
            try:
                from ocr_module import CurrencyOCR
                self.ocr = CurrencyOCR()
            except ImportError:
                pass
        
        self._load_model()
    
    def extract_features(self, image_data):
        """Extract features from image"""
        try:
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return None
            
            img = cv2.resize(img, (224, 224))
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            features = []
            
            # Color statistics in HSV
            for channel in range(3):
                channel_data = hsv[:,:,channel].flatten()
                features.append(np.mean(channel_data))
                features.append(np.std(channel_data))
                features.append(np.median(channel_data))
            
            # Edge statistics
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            features.append(np.sum(edges) / 255)
            
            return np.array(features).reshape(1, -1)
        except Exception as e:
            return None
    
    def _load_model(self):
        """Load trained model and classes"""
        try:
            if not os.path.exists(self.model_path):
                return
            
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            
            with open(self.classes_path, 'r') as f:
                self.classes = json.load(f)
            
            self.ready = True
            print(f"✓ Currency model loaded ({len(self.classes)} denominations)")
        except Exception as e:
            pass
    
    def predict(self, image_data, confidence_threshold=0.6, use_ocr=True) -> Optional[Dict]:
        """Predict currency denomination with optional OCR"""
        if not self.ready:
            return None
        
        try:
            features = self.extract_features(image_data)
            if features is None:
                return None
            
            class_id = self.model.predict(features)[0]
            confidence = float(self.model.predict_proba(features)[0].max())
            
            if confidence < confidence_threshold:
                return {
                    'success': False,
                    'result': 'Low confidence. Please try with a clearer image.',
                    'confidence': confidence,
                    'source': 'ML'
                }
            
            curr_info = self.classes[str(class_id)]
            denomination = curr_info['denomination']
            
            return {
                'success': True,
                'result': f"Detected: {curr_info['symbol']}",
                'denomination': denomination,
                'symbol': curr_info['symbol'],
                'confidence': confidence,
                'source': 'ML'
            }
        except Exception as e:
            return None


_med_predictor = None
_curr_predictor = None

def get_medication_predictor(enable_ocr=True):
    """Get or create medication predictor with optional OCR"""
    global _med_predictor
    if _med_predictor is None:
        _med_predictor = MedicationPredictor(enable_ocr=enable_ocr)
    return _med_predictor

def get_currency_predictor(enable_ocr=True):
    """Get or create currency predictor with optional OCR"""
    global _curr_predictor
    if _curr_predictor is None:
        _curr_predictor = CurrencyPredictor(enable_ocr=enable_ocr)
    return _curr_predictor

class MedicationPredictor:
    """Use trained medication model for predictions with OCR enhancement"""
    
    def __init__(self, model_path='models/medication_model.h5', 
                 classes_path='models/medication_classes.json', enable_ocr=True):
        self.model = None
        self.classes = None
        self.model_path = model_path
        self.classes_path = classes_path
        self.ready = False
        self.ocr = None
        self.enable_ocr = enable_ocr
        
        if enable_ocr:
            try:
                from ocr_module import MedicineOCR
                self.ocr = MedicineOCR()
            except ImportError:
                print("⚠️  OCR not available. Install pytesseract.")
        
        self._load_model()
    
    def _load_model(self):
        """Load trained model and classes"""
        try:
            if not os.path.exists(self.model_path):
                print(f"Model not found at {self.model_path}")
                print("Please run: python train_ml_models.py")
                return
            
            self.model = keras.models.load_model(self.model_path)
            
            with open(self.classes_path, 'r') as f:
                self.classes = json.load(f)
            
            self.ready = True
            print(f"✓ Medication model loaded ({len(self.classes)} classes)")
            if self.ocr and self.ocr.available:
                print(f"✓ OCR enabled for medication packets")
        except Exception as e:
            print(f"Error loading medication model: {e}")
    
    def predict(self, image_data, confidence_threshold=0.6, use_ocr=True) -> Optional[Dict]:
        """Predict medication from image with optional OCR"""
        if not self.ready:
            return None
        
        ml_result = self._predict_ml(image_data, confidence_threshold)
        
        # Try OCR if enabled and ML confidence is low
        if use_ocr and self.ocr and self.ocr.available:
            ocr_result = self.ocr.extract_text(image_data)
            
            if ocr_result and ocr_result.details['medication_name']:
                # OCR found medication info
                if ocr_result.confidence > 0.7:
                    # High OCR confidence, use it
                    return {
                        'success': True,
                        'result': f"Detected: {ocr_result.details['medication_name']}",
                        'medication': ocr_result.details['medication_name'],
                        'dosage': ocr_result.details['dosage'] or 'Standard dosage',
                        'batch': ocr_result.details['batch'],
                        'expiry': ocr_result.details['expiry'],
                        'confidence': ocr_result.confidence,
                        'source': 'OCR'
                    }
                elif ml_result:
                    # Combine ML and OCR
                    combined_confidence = (ml_result.get('confidence', 0) + ocr_result.confidence) / 2
                    return {
                        **ml_result,
                        'confidence': combined_confidence,
                        'source': 'ML+OCR',
                        'ocr_info': ocr_result.details
                    }
        
        return ml_result
    
    def _predict_ml(self, image_data, confidence_threshold=0.6) -> Optional[Dict]:
        """ML-only prediction"""
        try:
            # Preprocess image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Resize to model input size
            img_resized = cv2.resize(img, (224, 224))
            img_normalized = img_resized / 255.0
            img_batch = np.expand_dims(img_normalized, axis=0)
            
            # Predict
            predictions = self.model.predict(img_batch, verbose=0)
            class_id = np.argmax(predictions[0])
            confidence = float(predictions[0][class_id])
            
            if confidence < confidence_threshold:
                return {
                    'success': False,
                    'result': 'Low confidence. Please try with a clearer image.',
                    'confidence': confidence,
                    'source': 'ML'
                }
            
            med_info = self.classes[str(class_id)]
            
            return {
                'success': True,
                'result': f"Detected: {med_info['name']} - {med_info['dosage']}",
                'medication': med_info['name'],
                'dosage': med_info['dosage'],
                'confidence': confidence,
                'source': 'ML'
            }
        except Exception as e:
            print(f"Prediction error: {e}")
            return None


class CurrencyPredictor:
    """Use trained currency model for predictions with OCR enhancement"""
    
    def __init__(self, model_path='models/currency_model.h5',
                 classes_path='models/currency_classes.json', enable_ocr=True):
        self.model = None
        self.classes = None
        self.model_path = model_path
        self.classes_path = classes_path
        self.ready = False
        self.ocr = None
        self.enable_ocr = enable_ocr
        
        if enable_ocr:
            try:
                from ocr_module import CurrencyOCR
                self.ocr = CurrencyOCR()
            except ImportError:
                print("⚠️  OCR not available. Install pytesseract.")
        
        self._load_model()
    
    def _load_model(self):
        """Load trained model and classes"""
        try:
            if not os.path.exists(self.model_path):
                print(f"Model not found at {self.model_path}")
                print("Please run: python train_ml_models.py")
                return
            
            self.model = keras.models.load_model(self.model_path)
            
            with open(self.classes_path, 'r') as f:
                self.classes = json.load(f)
            
            self.ready = True
            print(f"✓ Currency model loaded ({len(self.classes)} denominations)")
            if self.ocr and self.ocr.available:
                print(f"✓ OCR enabled for currency recognition")
        except Exception as e:
            print(f"Error loading currency model: {e}")
    
    def predict(self, image_data, confidence_threshold=0.6, use_ocr=True) -> Optional[Dict]:
        """Predict currency denomination with optional OCR"""
        if not self.ready:
            return None
        
        ml_result = self._predict_ml(image_data, confidence_threshold)
        
        # Try OCR if enabled
        if use_ocr and self.ocr and self.ocr.available:
            ocr_result = self.ocr.extract_text(image_data)
            
            if ocr_result and ocr_result.details['denomination']:
                # OCR found denomination
                if ocr_result.confidence > 0.7 and ocr_result.details.get('is_valid', False):
                    # High OCR confidence and valid currency
                    denom = ocr_result.details['denomination']
                    return {
                        'success': True,
                        'result': f"Detected: ₹{denom}",
                        'denomination': denom,
                        'symbol': f"₹{denom}",
                        'confidence': ocr_result.confidence,
                        'source': 'OCR',
                        'is_valid': True
                    }
                elif ml_result:
                    # Combine ML and OCR
                    combined_confidence = (ml_result.get('confidence', 0) + ocr_result.confidence) / 2
                    return {
                        **ml_result,
                        'confidence': combined_confidence,
                        'source': 'ML+OCR',
                        'ocr_info': ocr_result.details
                    }
        
        return ml_result
    
    def _predict_ml(self, image_data, confidence_threshold=0.6) -> Optional[Dict]:
        """ML-only prediction"""
        try:
            # Preprocess image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Resize to model input size
            img_resized = cv2.resize(img, (224, 224))
            img_normalized = img_resized / 255.0
            img_batch = np.expand_dims(img_normalized, axis=0)
            
            # Predict
            predictions = self.model.predict(img_batch, verbose=0)
            class_id = np.argmax(predictions[0])
            confidence = float(predictions[0][class_id])
            
            if confidence < confidence_threshold:
                return {
                    'success': False,
                    'result': 'Low confidence. Please try with a clearer image.',
                    'confidence': confidence,
                    'source': 'ML'
                }
            
            curr_info = self.classes[str(class_id)]
            denomination = curr_info['denomination']
            
            return {
                'success': True,
                'result': f"Detected: {curr_info['symbol']}",
                'denomination': denomination,
                'symbol': curr_info['symbol'],
                'confidence': confidence,
                'source': 'ML'
            }
        except Exception as e:
            print(f"Prediction error: {e}")
            return None


# Global predictors (lazy loaded)
_med_predictor = None
_curr_predictor = None

def get_medication_predictor(enable_ocr=True):
    """Get or create medication predictor with optional OCR"""
    global _med_predictor
    if _med_predictor is None:
        _med_predictor = MedicationPredictor(enable_ocr=enable_ocr)
    return _med_predictor

def get_currency_predictor(enable_ocr=True):
    """Get or create currency predictor with optional OCR"""
    global _curr_predictor
    if _curr_predictor is None:
        _curr_predictor = CurrencyPredictor(enable_ocr=enable_ocr)
    return _curr_predictor
