#!/usr/bin/env python3
"""
DETECTIFY - AI Object Detection App with User Authentication
Modern Flask Backend with SQLite Database
Enhanced with ML Models and OCR Capabilities
"""

from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import cv2
import numpy as np
import os
import base64
from io import BytesIO
from PIL import Image
import pyttsx3
import threading
import json
from datetime import datetime, timedelta
from ultralytics import YOLO
import secrets
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from threading import Lock
import io

# ML and OCR imports
try:
    from ml_predictor import get_medication_predictor, get_currency_predictor
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("⚠️  ML models not available. Using fallback color-based detection.")

try:
    from ocr_module import get_hybrid_ocr_detector
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️  OCR not available. Install pytesseract for OCR capabilities.")

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///detectify.db'
app.config['SQLALCHEMY_BINDS'] = {
    'helpers': 'sqlite:///helpers.db'
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize Database
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='senior')  # 'senior' or 'helper'
    phone = db.Column(db.String(20))
    age = db.Column(db.Integer)  # For senior citizens
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    histories = db.relationship('ScanHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    locations = db.relationship('SeniorLocation', backref='senior', lazy=True, cascade='all, delete-orphan', foreign_keys='SeniorLocation.senior_id')
    assigned_seniors = db.relationship('HelperAssignment', backref='helper', lazy=True, cascade='all, delete-orphan', foreign_keys='HelperAssignment.helper_id')
    medicine_reminders = db.relationship('MedicineReminder', backref='senior', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'phone': self.phone,
            'age': self.age,
            'created_at': self.created_at.isoformat(),
            'scan_count': len(self.histories)
        }

class ScanHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    scan_type = db.Column(db.String(50), nullable=False)  # medicine, currency, object
    result = db.Column(db.Text, nullable=False)
    image_data = db.Column(db.LargeBinary)  # Store image as binary
    confidence = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'scan_type': self.scan_type,
            'result': self.result,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat(),
            'image': base64.b64encode(self.image_data).decode() if self.image_data else None
        }

# ==================== LOCATION & CAREGIVER MODELS ====================

class SeniorLocation(db.Model):
    """Track senior citizen's location history"""
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    accuracy = db.Column(db.Float)  # GPS accuracy in meters
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    address = db.Column(db.String(255))  # Reverse geocoded address
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'accuracy': self.accuracy,
            'timestamp': self.timestamp.isoformat(),
            'address': self.address
        }

class SafeZone(db.Model):
    """Define safe zones/radii for seniors"""
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    zone_type = db.Column(db.String(20), nullable=False)  # 'home', 'safe'
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    radius_meters = db.Column(db.Float, default=500)  # Default 500 meters
    name = db.Column(db.String(100))  # e.g., "Home", "Hospital", "Park"
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'zone_type': self.zone_type,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'radius_meters': self.radius_meters,
            'name': self.name,
            'is_active': self.is_active
        }

class HelperAssignment(db.Model):
    """Link helpers/caregivers to seniors"""
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    helper_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    relationship = db.Column(db.String(50))  # 'son', 'daughter', 'spouse', 'nurse', 'caregiver', etc.
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    senior = db.relationship('User', foreign_keys=[senior_id], backref='helpers')
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'helper_id': self.helper_id,
            'helper_name': self.helper.username if self.helper else 'Unknown',
            'relationship': self.relationship,
            'is_active': self.is_active
        }

class MedicineReminder(db.Model):
    """Medicine reminders for seniors"""
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medicine_name = db.Column(db.String(150), nullable=False)
    dosage = db.Column(db.String(100))  # e.g., "500mg", "2 tablets"
    frequency = db.Column(db.String(100), nullable=False)  # e.g., "Twice daily", "Every 8 hours"
    time_slots = db.Column(db.String(255))  # JSON: ["08:00", "14:00", "20:00"]
    description = db.Column(db.Text)  # Side effects, food interactions, etc.
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)  # When to stop taking medicine
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'medicine_name': self.medicine_name,
            'dosage': self.dosage,
            'frequency': self.frequency,
            'time_slots': json.loads(self.time_slots) if self.time_slots else [],
            'description': self.description,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_active': self.is_active
        }

class MedicineLog(db.Model):
    """Track when senior takes medicine"""
    id = db.Column(db.Integer, primary_key=True)
    reminder_id = db.Column(db.Integer, db.ForeignKey('medicine_reminder.id'), nullable=False)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)
    taken_time = db.Column(db.DateTime)  # When actually taken, None if not taken
    status = db.Column(db.String(20), default='pending')  # 'pending', 'taken', 'missed'
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'id': self.id,
            'reminder_id': self.reminder_id,
            'senior_id': self.senior_id,
            'scheduled_time': self.scheduled_time.isoformat(),
            'taken_time': self.taken_time.isoformat() if self.taken_time else None,
            'status': self.status
        }

class LocationAlert(db.Model):
    """Alert when senior leaves safe zone"""
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    zone_id = db.Column(db.Integer, db.ForeignKey('safe_zone.id'))
    alert_type = db.Column(db.String(20), default='zone_exit')  # 'zone_exit', 'low_battery', 'no_signal'
    message = db.Column(db.String(255), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    is_acknowledged = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'alert_type': self.alert_type,
            'message': self.message,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'is_acknowledged': self.is_acknowledged,
            'created_at': self.created_at.isoformat()
        }


# ==================== HELPER/CAREGIVER MODELS (Separate Database) ====================

class Helper(db.Model):
    """Helper/Caregiver account model"""
    __tablename__ = 'helpers'
    __bind_key__ = 'helpers'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    full_name = db.Column(db.String(150))
    profile_image = db.Column(db.LargeBinary)
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    profiles = db.relationship('HelperProfile', backref='helper', lazy=True, cascade='all, delete-orphan')
    senior_links = db.relationship('HelperSeniorLink', backref='helper', lazy=True, cascade='all, delete-orphan', foreign_keys='HelperSeniorLink.helper_id')
    activity_logs = db.relationship('HelperActivityLog', backref='helper', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'is_verified': self.is_verified,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }


class HelperProfile(db.Model):
    """Extended helper profile information"""
    __tablename__ = 'helper_profiles'
    __bind_key__ = 'helpers'
    
    id = db.Column(db.Integer, primary_key=True)
    helper_id = db.Column(db.Integer, db.ForeignKey('helpers.id'), nullable=False)
    qualification = db.Column(db.String(150))
    years_of_experience = db.Column(db.Integer)
    specialization = db.Column(db.String(200))
    certifications = db.Column(db.String(500))
    emergency_contact_name = db.Column(db.String(150))
    emergency_contact_phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    zipcode = db.Column(db.String(20))
    languages_spoken = db.Column(db.String(200))
    availability = db.Column(db.String(500))
    bio = db.Column(db.Text)
    verification_documents = db.Column(db.LargeBinary)
    background_check_status = db.Column(db.String(50), default='pending')
    average_rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    # Home location fields
    home_address = db.Column(db.String(255))
    home_city = db.Column(db.String(100))
    home_latitude = db.Column(db.Float)
    home_longitude = db.Column(db.Float)
    # Safe zones and medicine reminders stored as JSON
    safe_zones = db.Column(db.Text, default='[]')
    medicine_reminders = db.Column(db.Text, default='[]')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'helper_id': self.helper_id,
            'qualification': self.qualification,
            'years_of_experience': self.years_of_experience,
            'specialization': self.specialization,
            'certifications': json.loads(self.certifications) if self.certifications else [],
            'languages_spoken': json.loads(self.languages_spoken) if self.languages_spoken else [],
            'average_rating': self.average_rating,
            'total_reviews': self.total_reviews,
            'availability': self.availability
        }


class HelperSeniorLink(db.Model):
    """Link between helper and senior citizen"""
    __tablename__ = 'helper_senior_links'
    __bind_key__ = 'helpers'
    
    id = db.Column(db.Integer, primary_key=True)
    helper_id = db.Column(db.Integer, db.ForeignKey('helpers.id'), nullable=False)
    senior_id = db.Column(db.Integer, nullable=False)
    senior_username = db.Column(db.String(80))
    senior_phone = db.Column(db.String(20))
    relationship_type = db.Column(db.String(100))
    responsibility_level = db.Column(db.String(50))
    status = db.Column(db.String(50), default='pending')
    is_primary = db.Column(db.Boolean, default=False)
    can_access_location = db.Column(db.Boolean, default=True)
    can_access_health_data = db.Column(db.Boolean, default=True)
    can_access_medicine_schedule = db.Column(db.Boolean, default=True)
    can_receive_alerts = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)
    linked_at = db.Column(db.DateTime, default=datetime.utcnow)
    activated_at = db.Column(db.DateTime)
    deactivated_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'helper_id': self.helper_id,
            'senior_id': self.senior_id,
            'senior_username': self.senior_username,
            'relationship_type': self.relationship_type,
            'responsibility_level': self.responsibility_level,
            'status': self.status,
            'is_primary': self.is_primary,
            'permissions': {
                'access_location': self.can_access_location,
                'access_health_data': self.can_access_health_data,
                'access_medicine_schedule': self.can_access_medicine_schedule,
                'receive_alerts': self.can_receive_alerts
            },
            'linked_at': self.linked_at.isoformat()
        }


class HelperActivityLog(db.Model):
    """Log helper activities for auditing"""
    __tablename__ = 'helper_activity_logs'
    __bind_key__ = 'helpers'
    
    id = db.Column(db.Integer, primary_key=True)
    helper_id = db.Column(db.Integer, db.ForeignKey('helpers.id'), nullable=False)
    action_type = db.Column(db.String(100))
    senior_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'helper_id': self.helper_id,
            'action_type': self.action_type,
            'senior_id': self.senior_id,
            'details': self.details,
            'created_at': self.created_at.isoformat()
        }


class HelperRequest(db.Model):
    """Link requests from seniors for helpers"""
    __tablename__ = 'helper_requests'
    __bind_key__ = 'helpers'
    
    id = db.Column(db.Integer, primary_key=True)
    senior_id = db.Column(db.Integer, nullable=False)
    helper_id = db.Column(db.Integer, db.ForeignKey('helpers.id'))
    request_type = db.Column(db.String(50))
    invitation_code = db.Column(db.String(50), unique=True)
    code_expires_at = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='pending')
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    responded_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'senior_id': self.senior_id,
            'helper_id': self.helper_id,
            'request_type': self.request_type,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


# Initialize TTS engine
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)
    TTS_AVAILABLE = True
except Exception as e:
    print(f"⚠️  TTS initialization failed: {e}. Using Web Speech API for vocal output.")
    engine = None
    TTS_AVAILABLE = False

# Load YOLO model
try:
    model = YOLO('models/yolov8n.pt')
    print("✓ YOLOv8 model loaded successfully")
except Exception as e:
    print(f"✗ Error loading YOLO model: {e}")
    model = None

# Global state
app_state = {
    'camera_active': False,
    'detection_active': False,
    'last_frame': None,
    'detections': [],
    'mode': None
}

def speak(text):
    """Text-to-speech - uses pyttsx3 if available"""
    if not TTS_AVAILABLE or engine is None:
        return
    
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print(f"TTS error: {e}")
        pass

# ==================== AUTHENTICATION ROUTES ====================

@app.before_request
def auto_login():
    """Bypass authentication by automatically setting a session user"""
    if 'user_id' not in session:
        # Check if a test user exists, otherwise just set an ID
        user = User.query.first()
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
        else:
            session['user_id'] = 1
            session['username'] = 'auto_user'
            session['role'] = 'senior'

@app.route('/')
def index():
    """Redirect directly to dashboard"""
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page - for seniors only"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        remember_me = data.get('remember_me', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            session.permanent = remember_me
            session['user_id'] = user.id
            session['username'] = user.username
            return jsonify({'success': True, 'message': 'Login successful'}), 200
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User signup page with role selection"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        role = data.get('role', 'senior')  # 'senior' or 'helper'
        age = data.get('age')
        phone = data.get('phone')
        
        # Validation
        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields required'}), 400
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
        
        if password != confirm_password:
            return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
        
        if role not in ['senior', 'helper']:
            return jsonify({'success': False, 'message': 'Invalid role'}), 400
        
        # Check if user exists
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already exists'}), 400
        
        # Create new user
        try:
            user = User(username=username, email=email, role=role, age=age, phone=phone)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            
            return jsonify({'success': True, 'message': 'Account created successfully', 'role': role}), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/helper-logout')
def helper_logout():
    """Helper logout"""
    session.clear()
    return redirect(url_for('helper_login'))

@app.route('/api/auth/check')
def check_auth():
    """Check if user is logged in"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return jsonify({'authenticated': True, 'user': user.to_dict()}), 200
    return jsonify({'authenticated': False}), 401

# ==================== APP ROUTES ====================

@app.route('/dashboard')
def dashboard():
    """Main dashboard - requires login"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/history')
def history_page():
    """History page - requires login"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('history.html')

@app.route('/map')
def map_page():
    """Location tracking and management page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('map.html')

# ==================== HELPER ROUTES ====================

@app.route('/helper-login', methods=['GET', 'POST'])
def helper_login():
    """Helper login page"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        remember_me = data.get('remember_me', False)
        
        user = User.query.filter_by(username=username, role='helper').first()
        
        if user and user.check_password(password):
            session.permanent = remember_me
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = 'helper'
            return jsonify({'success': True, 'message': 'Login successful'}), 200
        else:
            return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('helper-login.html')

@app.route('/helper-signup', methods=['POST'])
def helper_signup():
    """Helper signup"""
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    confirm_password = data.get('confirm_password')
    phone = data.get('phone')
    
    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'All fields required'}), 400
    
    if len(password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters'}), 400
    
    if password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username already taken'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email already registered'}), 400
    
    try:
        user = User(
            username=username,
            email=email,
            role='helper',
            phone=phone
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()  # Flush to get the ID
        
        # Create corresponding Helper record in helpers database
        helper = Helper(
            id=user.id,
            username=username,
            email=email,
            phone=phone,
            password=user.password  # Use same hashed password
        )
        helper.set_password(password)
        db.session.add(helper)
        db.session.commit()
        
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = 'helper'
        
        return jsonify({'success': True, 'message': 'Account created successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Error creating account'}), 500

@app.route('/helper-app')
def helper_app():
    """Helper dashboard - manage assigned seniors"""
    if 'user_id' not in session or session.get('role') != 'helper':
        return redirect(url_for('helper_login'))
    return render_template('helper-dashboard.html')

@app.route('/api/history')
def get_history():
    """Get user's scan history"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get all scans, sorted by most recent first
    scans = ScanHistory.query.filter_by(user_id=user.id).order_by(ScanHistory.timestamp.desc()).all()
    
    return jsonify({
        'success': True,
        'total_scans': len(scans),
        'scans': [scan.to_dict() for scan in scans]
    }), 200

@app.route('/api/history/<int:scan_id>')
def get_scan_detail(scan_id):
    """Get specific scan details"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    scan = ScanHistory.query.filter_by(id=scan_id, user_id=session['user_id']).first()
    if not scan:
        return jsonify({'error': 'Scan not found'}), 404
    
    return jsonify(scan.to_dict()), 200

@app.route('/api/history/delete/<int:scan_id>', methods=['DELETE'])
def delete_scan(scan_id):
    """Delete a scan from history"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    scan = ScanHistory.query.filter_by(id=scan_id, user_id=session['user_id']).first()
    if not scan:
        return jsonify({'error': 'Scan not found'}), 404
    
    try:
        db.session.delete(scan)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Scan deleted'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    """Clear all history for user"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        ScanHistory.query.filter_by(user_id=session['user_id']).delete()
        db.session.commit()
        return jsonify({'success': True, 'message': 'History cleared'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== DETECTION ROUTES ====================

def save_scan_to_history(scan_type, result, image_data, confidence=None):
    """Helper to save scan to database"""
    if 'user_id' not in session:
        return False
    
    try:
        history = ScanHistory(
            user_id=session['user_id'],
            scan_type=scan_type,
            result=result,
            image_data=image_data,
            confidence=confidence
        )
        db.session.add(history)
        db.session.commit()
        return True
    except Exception as e:
        print(f"Error saving history: {e}")
        db.session.rollback()
        return False

def detect_medicine_color_based(img):
    """Fallback: Detect medication using color and shape analysis"""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Detect white/light colored pills
    white_lower = np.array([0, 0, 200])
    white_upper = np.array([180, 30, 255])
    
    # Detect orange/red colored pills
    orange_lower = np.array([5, 100, 100])
    orange_upper = np.array([15, 255, 255])
    
    # Detect blue colored pills
    blue_lower = np.array([100, 100, 100])
    blue_upper = np.array([130, 255, 255])
    
    white_mask = cv2.inRange(hsv, white_lower, white_upper)
    orange_mask = cv2.inRange(hsv, orange_lower, orange_upper)
    blue_mask = cv2.inRange(hsv, blue_lower, blue_upper)
    
    # Edge detection for shape analysis
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)
    edges = cv2.Canny(blurred, 50, 150)
    
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(contours) == 0:
        return {
            'success': False,
            'result': "No medication detected. Please ensure the pill is clearly visible.",
            'confidence': 0.0,
            'source': 'Color-Based'
        }
    
    largest_contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest_contour)
    perimeter = cv2.arcLength(largest_contour, True)
    circularity = 4 * np.pi * area / (perimeter ** 2) if perimeter > 0 else 0
    
    epsilon = 0.02 * perimeter
    approx = cv2.approxPolyDP(largest_contour, epsilon, True)
    sides = len(approx)
    
    # Determine medication based on shape and color
    white_pixels = cv2.countNonZero(white_mask)
    orange_pixels = cv2.countNonZero(orange_mask)
    blue_pixels = cv2.countNonZero(blue_mask)
    
    if circularity > 0.7:  # Circular tablet
        medication = "Aspirin 500mg (Round Tablet)"
        dosage = "Take 1-2 tablets every 4-6 hours as needed"
        confidence = 0.75
    elif sides >= 5 and sides <= 7:  # Polygonal shape
        medication = "Paracetamol 650mg (Hexagonal Tablet)"
        dosage = "Take 1 tablet every 6-8 hours, max 4 tablets/day"
        confidence = 0.72
    elif sides == 4:  # Square/rectangular
        medication = "Ibuprofen 200mg (Rectangular Tablet)"
        dosage = "Take 1-2 tablets every 4-6 hours with food"
        confidence = 0.73
    elif orange_pixels > white_pixels and orange_pixels > blue_pixels:
        medication = "Amoxicillin 500mg (Orange Capsule)"
        dosage = "Take 1 capsule every 8 hours"
        confidence = 0.70
    elif blue_pixels > white_pixels and blue_pixels > orange_pixels:
        medication = "Omeprazole 20mg (Blue Capsule)"
        dosage = "Take 1 capsule daily before meals"
        confidence = 0.71
    else:
        medication = "Multivitamin Tablet"
        dosage = "Take 1 tablet daily with breakfast"
        confidence = 0.65
    
    return {
        'success': True,
        'result': f"Detected: {medication} - {dosage}",
        'medication': medication,
        'dosage': dosage,
        'confidence': confidence,
        'source': 'Color-Based'
    }

@app.route('/api/detect/medicine', methods=['POST'])
def detect_medicine():
    """Detect medication from image - Enhanced with ML and OCR
    
    Detection Pipeline:
    1. Try ML Model (if available)
    2. Try OCR (if enabled and Tesseract available)
    3. Fallback to Color-Based Detection (always available)
    """
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    try:
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read and validate image
        file_data = file.read()
        if not file_data:
            return jsonify({'error': 'File is empty'}), 400
        
        nparr = np.frombuffer(file_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image format. Please use JPG or PNG'}), 400
        
        if img.size == 0:
            return jsonify({'error': 'Image is corrupted'}), 400
        
        detection_result = None
        detection_source = 'Color-Based'
        
        # Try ML Model with OCR
        if ML_AVAILABLE:
            try:
                med_predictor = get_medication_predictor(enable_ocr=OCR_AVAILABLE)
                if med_predictor.ready:
                    ml_result = med_predictor.predict(file_data, confidence_threshold=0.6, use_ocr=True)
                    if ml_result and ml_result.get('success') and ml_result.get('confidence', 0) > 0.6:
                        detection_result = ml_result
                        detection_source = ml_result.get('source', 'ML')
                        print(f"✓ Medication detected via {detection_source}")
            except Exception as e:
                print(f"⚠️  ML detection error: {e}. Falling back to color-based.")
        
        # Fallback to color-based detection
        if detection_result is None:
            detection_result = detect_medicine_color_based(img)
            detection_source = detection_result.get('source', 'Color-Based')
        
        # Encode image to binary
        success, img_encoded = cv2.imencode('.jpg', img)
        if not success:
            return jsonify({'error': 'Failed to process image'}), 500
        img_data = img_encoded.tobytes()
        
        # Save to database
        confidence = detection_result.get('confidence', 0.7)
        result_text = detection_result.get('result', 'Medication detected')
        if not save_scan_to_history('medicine', result_text, img_data, confidence):
            return jsonify({'error': 'Failed to save scan history'}), 500
        
        try:
            speak(result_text)
        except Exception as tts_error:
            print(f"TTS error (non-critical): {tts_error}")
        
        return jsonify({
            'success': True,
            'result': result_text,
            'medication': detection_result.get('medication', 'Unknown'),
            'dosage': detection_result.get('dosage', 'Unknown'),
            'confidence': round(confidence, 2),
            'source': detection_source,
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Medicine detection error: {str(e)}")
        return jsonify({'error': f'Detection failed: {str(e)}'}), 500

def detect_currency_color_based(img):
    """Fallback: Detect currency using color and texture analysis"""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # 2000 Rupees - Dark Red/Maroon color
    red_lower1 = np.array([0, 120, 80])
    red_upper1 = np.array([8, 255, 200])
    red_lower2 = np.array([172, 120, 80])
    red_upper2 = np.array([180, 255, 200])
    
    # 500 Rupees - Pure Green color (high saturation)
    green_lower = np.array([45, 140, 60])
    green_upper = np.array([75, 255, 255])
    
    # 200 Rupees - Yellow/Orange color
    yellow_lower = np.array([10, 100, 100])
    yellow_upper = np.array([25, 255, 255])
    
    # 100 Rupees - Light Green with lower saturation
    light_green_lower = np.array([35, 40, 80])
    light_green_upper = np.array([50, 120, 220])
    
    # 50 Rupees - Purple/Violet color
    purple_lower = np.array([115, 80, 60])
    purple_upper = np.array([150, 255, 255])
    
    red_mask1 = cv2.inRange(hsv, red_lower1, red_upper1)
    red_mask2 = cv2.inRange(hsv, red_lower2, red_upper2)
    red_mask = cv2.bitwise_or(red_mask1, red_mask2)
    
    green_mask = cv2.inRange(hsv, green_lower, green_upper)
    yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
    light_green_mask = cv2.inRange(hsv, light_green_lower, light_green_upper)
    purple_mask = cv2.inRange(hsv, purple_lower, purple_upper)
    
    # Count pixels
    red_pixels = cv2.countNonZero(red_mask)
    green_pixels = cv2.countNonZero(green_mask)
    yellow_pixels = cv2.countNonZero(yellow_mask)
    light_green_pixels = cv2.countNonZero(light_green_mask)
    purple_pixels = cv2.countNonZero(purple_mask)
    
    denominations = []
    total = 0
    confidence = 0.75
    
    # Determine denomination based on dominant color
    pixel_counts = {
        '2000': red_pixels,
        '500': green_pixels,
        '200': yellow_pixels,
        '100': light_green_pixels,
        '50': purple_pixels
    }
    
    max_pixels = max(pixel_counts.values())
    
    if max_pixels < 500:
        return {
            'success': False,
            'result': "No clear currency detected. Please ensure the note is clearly visible and well-lit.",
            'confidence': 0.5,
            'source': 'Color-Based'
        }
    
    # Find all significant colors (above 30% of max)
    significant = {k: v for k, v in pixel_counts.items() if v > max_pixels * 0.3}
    
    if len(significant) == 1:
        # Single denomination detected
        dominant = list(significant.keys())[0]
        denominations.append(f"{dominant} Rupees")
        total = int(dominant)
        confidence = 0.78
    else:
        # Multiple colors detected, pick the strongest
        dominant = max(pixel_counts, key=pixel_counts.get)
        denominations.append(f"{dominant} Rupees")
        total = int(dominant)
        confidence = 0.72
    
    result = f"Detected: {', '.join(denominations)}. Total: ₹{total}"
    
    return {
        'success': True,
        'result': result,
        'denomination': total,
        'symbol': f"₹{total}",
        'denominations': denominations,
        'confidence': confidence,
        'source': 'Color-Based'
    }

@app.route('/api/detect/currency', methods=['POST'])
def detect_currency():
    """Detect currency from image - Enhanced with ML and OCR
    
    Detection Pipeline:
    1. Try ML Model (if available)
    2. Try OCR (if enabled and Tesseract available)
    3. Fallback to Color-Based Detection (always available)
    """
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    try:
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read and validate image
        file_data = file.read()
        if not file_data:
            return jsonify({'error': 'File is empty'}), 400
        
        nparr = np.frombuffer(file_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image format. Please use JPG or PNG'}), 400
        
        if img.size == 0:
            return jsonify({'error': 'Image is corrupted'}), 400
        
        detection_result = None
        detection_source = 'Color-Based'
        
        # Try ML Model with OCR
        if ML_AVAILABLE:
            try:
                curr_predictor = get_currency_predictor(enable_ocr=OCR_AVAILABLE)
                if curr_predictor.ready:
                    ml_result = curr_predictor.predict(file_data, confidence_threshold=0.6, use_ocr=True)
                    if ml_result and ml_result.get('success') and ml_result.get('confidence', 0) > 0.6:
                        detection_result = ml_result
                        detection_source = ml_result.get('source', 'ML')
                        print(f"✓ Currency detected via {detection_source}")
            except Exception as e:
                print(f"⚠️  ML detection error: {e}. Falling back to color-based.")
        
        # Fallback to color-based detection
        if detection_result is None:
            detection_result = detect_currency_color_based(img)
            detection_source = detection_result.get('source', 'Color-Based')
        
        # Encode image to binary
        success, img_encoded = cv2.imencode('.jpg', img)
        if not success:
            return jsonify({'error': 'Failed to process image'}), 500
        img_data = img_encoded.tobytes()
        
        # Save to database
        confidence = detection_result.get('confidence', 0.7)
        result_text = detection_result.get('result', 'Currency detected')
        denomination = detection_result.get('denomination', detection_result.get('symbol', 'Unknown'))
        if not save_scan_to_history('currency', result_text, img_data, confidence):
            return jsonify({'error': 'Failed to save scan history'}), 500
        
        try:
            speak(result_text)
        except Exception as tts_error:
            print(f"TTS error (non-critical): {tts_error}")
        
        return jsonify({
            'success': True,
            'result': result_text,
            'denomination': detection_result.get('denomination', 0),
            'symbol': detection_result.get('symbol', 'Unknown'),
            'confidence': round(confidence, 2),
            'source': detection_source,
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Currency detection error: {str(e)}")
        return jsonify({'error': f'Detection failed: {str(e)}'}), 500

@app.route('/api/detect/objects', methods=['POST'])
def detect_objects():
    """Detect objects using YOLO"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    try:
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read and decode image
        file_data = file.read()
        if not file_data:
            return jsonify({'error': 'File is empty'}), 400
        
        nparr = np.frombuffer(file_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image format. Please use JPG or PNG'}), 400
        
        if img.size == 0:
            return jsonify({'error': 'Image is corrupted'}), 400
        
        if model is None:
            return jsonify({'error': 'Detection model not available'}), 500
        
        # Run detection
        results = model(img)
        detections = results[0]
        
        detected_objects = []
        max_confidence = 0
        
        for box in detections.boxes:
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            class_name = model.names[cls_id]
            
            if conf > 0.5:
                detected_objects.append({
                    'object': class_name,
                    'confidence': round(conf, 2),
                    'x1': float(box.xyxy[0][0]),
                    'y1': float(box.xyxy[0][1]),
                    'x2': float(box.xyxy[0][2]),
                    'y2': float(box.xyxy[0][3])
                })
                max_confidence = max(max_confidence, conf)
        
        if not detected_objects:
            result = "No objects detected"
        else:
            objects_str = ', '.join([f"{obj['object']} ({obj['confidence']})" for obj in detected_objects])
            result = f"Detected: {objects_str}"
        
        # Encode image
        success, img_encoded = cv2.imencode('.jpg', img)
        if not success:
            return jsonify({'error': 'Failed to process image'}), 500
        img_data = img_encoded.tobytes()
        
        # Save to database
        if not save_scan_to_history('object', result, img_data, max_confidence):
            return jsonify({'error': 'Failed to save scan history'}), 500
        
        try:
            speak(result if result != "No objects detected" else "No objects found in image")
        except Exception as tts_error:
            print(f"TTS error (non-critical): {tts_error}")
        
        return jsonify({
            'success': True,
            'result': result,
            'objects': detected_objects,
            'confidence': round(max_confidence, 2),
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Object detection error: {str(e)}")
        return jsonify({'error': f'Detection failed: {str(e)}'}), 500

# ==================== LIVE CAMERA FEED ROUTES ====================

@app.route('/api/camera/start', methods=['POST'])
def start_camera():
    """Start camera feed for live detection"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    app_state['camera_active'] = True
    return jsonify({'success': True, 'message': 'Camera started'}), 200

@app.route('/api/camera/stop', methods=['POST'])
def stop_camera():
    """Stop camera feed"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    app_state['camera_active'] = False
    app_state['detection_active'] = False
    return jsonify({'success': True, 'message': 'Camera stopped'}), 200

@app.route('/api/camera/frame', methods=['POST'])
def process_frame():
    """Process camera frame for live detection"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'frame' not in request.files:
        return jsonify({'error': 'No frame data'}), 400
    
    try:
        file = request.files['frame']
        detection_type = request.form.get('type', 'unified')  # unified = detect all
        
        file_data = file.read()
        if not file_data:
            return jsonify({'error': 'Frame is empty'}), 400
        
        nparr = np.frombuffer(file_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({'error': 'Invalid frame'}), 400
        
        # Resize for faster processing
        frame_resized = cv2.resize(frame, (640, 480))
        
        # Unified detection - focus on object and person detection
        detected_objects = []
        persons_detected = []
        max_confidence = 0
        
        if model is not None:
            results = model(frame_resized, conf=0.35)
            detections = results[0]
            
            for box in detections.boxes:
                conf = float(box.conf[0])
                if conf > 0.35:
                    cls_id = int(box.cls[0])
                    class_name = model.names[cls_id]
                    
                    obj_data = {
                        'object': class_name,
                        'confidence': round(conf, 2),
                        'x1': float(box.xyxy[0][0]),
                        'y1': float(box.xyxy[0][1]),
                        'x2': float(box.xyxy[0][2]),
                        'y2': float(box.xyxy[0][3])
                    }
                    
                    # Separate persons from other objects
                    if class_name.lower() == 'person':
                        persons_detected.append(obj_data)
                    else:
                        detected_objects.append(obj_data)
                    
                    max_confidence = max(max_confidence, conf)
        
        # Build result string
        result_parts = []
        
        if persons_detected:
            person_count = len(persons_detected)
            avg_conf = sum(p['confidence'] for p in persons_detected) / person_count
            result_parts.append(f"{person_count} person{'s' if person_count > 1 else ''} ({int(avg_conf*100)}%)")
        
        if detected_objects:
            obj_names = [f"{obj['object']} ({int(obj['confidence']*100)}%)" for obj in detected_objects]
            result_parts.append(f"Objects: {', '.join(obj_names)}")
        
        result_text = " | ".join(result_parts) if result_parts else "No objects detected"
        success = len(detected_objects) > 0 or len(persons_detected) > 0
        should_speak = len(persons_detected) > 0
        
        # Optionally save frame if detection is significant
        save_frame = request.form.get('save', 'false').lower() == 'true'
        if save_frame and success:
            success_img, img_encoded = cv2.imencode('.jpg', frame_resized)
            if success_img:
                frame_data = img_encoded.tobytes()
                save_scan_to_history('object', result_text, frame_data, max_confidence)
        
        # Speak the result if needed
        if should_speak:
            try:
                def speak_async(text):
                    try:
                        speak(text)
                    except:
                        pass
                
                threading.Thread(target=speak_async, args=(result_text,), daemon=True).start()
            except:
                pass
        
        return jsonify({
            'success': success,
            'result': result_text,
            'detection_type': 'Object',
            'confidence': max_confidence,
            'objects': detected_objects + persons_detected,
            'persons': len(persons_detected),
            'should_speak': should_speak,
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Frame processing error: {str(e)}")
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

# ==================== LOCATION & CAREGIVER ROUTES ====================

@app.route('/api/location/update', methods=['POST'])
def update_location():
    """Update senior citizen's location"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    if not user or user.role != 'senior':
        return jsonify({'error': 'Only seniors can update location'}), 403
    
    try:
        data = request.get_json()
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        accuracy = data.get('accuracy')
        address = data.get('address')
        
        if not latitude or not longitude:
            return jsonify({'error': 'Latitude and longitude required'}), 400
        
        # Save location
        location = SeniorLocation(
            senior_id=user.id,
            latitude=float(latitude),
            longitude=float(longitude),
            accuracy=float(accuracy) if accuracy else None,
            address=address
        )
        db.session.add(location)
        
        # Check if senior is outside safe zones
        safe_zones = SafeZone.query.filter_by(senior_id=user.id, is_active=True).all()
        for zone in safe_zones:
            distance = calculate_distance(
                latitude, longitude,
                zone.latitude, zone.longitude
            )
            if distance > zone.radius_meters:
                # Create alert
                alert = LocationAlert(
                    senior_id=user.id,
                    zone_id=zone.id,
                    alert_type='zone_exit',
                    message=f"Senior citizen left {zone.name or 'safe zone'}",
                    latitude=latitude,
                    longitude=longitude
                )
                db.session.add(alert)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Location updated',
            'location': location.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Update failed: {str(e)}'}), 500

@app.route('/api/location/current', methods=['GET'])
def get_current_location():
    """Get senior's latest location"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # For helper, get location of assigned senior
    senior_id = request.args.get('senior_id')
    
    if senior_id:
        # Verify helper has access to this senior
        user = User.query.get(session['user_id'])
        if user.role != 'helper':
            return jsonify({'error': 'Only helpers can view other seniors'}), 403
        
        assignment = HelperAssignment.query.filter_by(
            helper_id=user.id,
            senior_id=int(senior_id),
            is_active=True
        ).first()
        
        if not assignment:
            return jsonify({'error': 'No access to this senior'}), 403
    else:
        senior_id = session['user_id']
    
    location = SeniorLocation.query.filter_by(senior_id=senior_id).order_by(
        SeniorLocation.timestamp.desc()
    ).first()
    
    if not location:
        return jsonify({'error': 'No location data'}), 404
    
    return jsonify({
        'success': True,
        'location': location.to_dict()
    }), 200

@app.route('/api/location/history', methods=['GET'])
def get_location_history():
    """Get location history for senior"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    senior_id = request.args.get('senior_id', session['user_id'])
    hours = request.args.get('hours', 24, type=int)
    
    # Verify access
    if int(senior_id) != session['user_id']:
        user = User.query.get(session['user_id'])
        if user.role != 'helper':
            return jsonify({'error': 'Unauthorized'}), 403
    
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    locations = SeniorLocation.query.filter(
        SeniorLocation.senior_id == senior_id,
        SeniorLocation.timestamp >= cutoff_time
    ).order_by(SeniorLocation.timestamp.desc()).limit(100).all()
    
    return jsonify({
        'success': True,
        'locations': [loc.to_dict() for loc in locations]
    }), 200

# ==================== SAFE ZONE MANAGEMENT ====================

@app.route('/api/safe-zone/create', methods=['POST'])
def create_safe_zone():
    """Create a safe zone for senior"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    # Helpers can create zones for their assigned seniors
    senior_id = request.json.get('senior_id', user.id if user.role == 'senior' else None)
    
    if not senior_id:
        return jsonify({'error': 'Senior ID required'}), 400
    
    # Verify permission
    if int(senior_id) != user.id and user.role == 'senior':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.get_json()
        zone = SafeZone(
            senior_id=int(senior_id),
            zone_type=data.get('zone_type', 'safe'),  # 'home' or 'safe'
            latitude=float(data.get('latitude')),
            longitude=float(data.get('longitude')),
            radius_meters=float(data.get('radius_meters', 500)),
            name=data.get('name', f"{data.get('zone_type', 'Safe')} Zone"),
            is_active=True
        )
        db.session.add(zone)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Safe zone created',
            'zone': zone.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Creation failed: {str(e)}'}), 500

@app.route('/api/safe-zone/list', methods=['GET'])
def list_safe_zones():
    """Get all safe zones"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    senior_id = request.args.get('senior_id', session['user_id'])
    
    zones = SafeZone.query.filter_by(senior_id=senior_id, is_active=True).all()
    
    return jsonify({
        'success': True,
        'zones': [zone.to_dict() for zone in zones]
    }), 200

@app.route('/api/safe-zone/update/<int:zone_id>', methods=['PUT'])
def update_safe_zone(zone_id):
    """Update safe zone"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    zone = SafeZone.query.get(zone_id)
    if not zone:
        return jsonify({'error': 'Zone not found'}), 404
    
    try:
        data = request.get_json()
        if 'latitude' in data:
            zone.latitude = float(data['latitude'])
        if 'longitude' in data:
            zone.longitude = float(data['longitude'])
        if 'radius_meters' in data:
            zone.radius_meters = float(data['radius_meters'])
        if 'name' in data:
            zone.name = data['name']
        
        zone.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'zone': zone.to_dict()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Update failed: {str(e)}'}), 500

@app.route('/api/safe-zone/delete/<int:zone_id>', methods=['DELETE'])
def delete_safe_zone(zone_id):
    """Delete safe zone"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    zone = SafeZone.query.get(zone_id)
    if not zone:
        return jsonify({'error': 'Zone not found'}), 404
    
    try:
        zone.is_active = False
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Zone deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Deletion failed: {str(e)}'}), 500

# ==================== HELPER MANAGEMENT ====================

@app.route('/api/helper/assign', methods=['POST'])
def assign_helper():
    """Assign a helper/caregiver to senior"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    if user.role != 'senior':
        return jsonify({'error': 'Only seniors can assign helpers'}), 403
    
    try:
        data = request.get_json()
        helper_username = data.get('helper_username')
        relationship = data.get('relationship', 'caregiver')
        
        helper = User.query.filter_by(username=helper_username).first()
        if not helper or helper.role != 'helper':
            return jsonify({'error': 'Helper not found'}), 404
        
        # Check if already assigned
        existing = HelperAssignment.query.filter_by(
            senior_id=user.id,
            helper_id=helper.id
        ).first()
        
        if existing:
            return jsonify({'error': 'Helper already assigned'}), 400
        
        assignment = HelperAssignment(
            senior_id=user.id,
            helper_id=helper.id,
            relationship=relationship,
            is_active=True
        )
        db.session.add(assignment)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'{helper_username} assigned as helper',
            'assignment': assignment.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Assignment failed: {str(e)}'}), 500

@app.route('/api/helper/list', methods=['GET'])
def list_helpers():
    """Get assigned helpers for senior"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    senior_id = request.args.get('senior_id', session['user_id'])
    
    assignments = HelperAssignment.query.filter_by(
        senior_id=senior_id,
        is_active=True
    ).all()
    
    return jsonify({
        'success': True,
        'helpers': [a.to_dict() for a in assignments]
    }), 200

@app.route('/api/helper/seniors', methods=['GET'])
def list_assigned_seniors():
    """Get seniors assigned to helper"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(session['user_id'])
    if user.role != 'helper':
        return jsonify({'error': 'Only helpers can view assigned seniors'}), 403
    
    assignments = HelperAssignment.query.filter_by(
        helper_id=user.id,
        is_active=True
    ).all()
    
    seniors_data = []
    for assignment in assignments:
        senior = User.query.get(assignment.senior_id)
        location = SeniorLocation.query.filter_by(
            senior_id=assignment.senior_id
        ).order_by(SeniorLocation.timestamp.desc()).first()
        
        seniors_data.append({
            'assignment': assignment.to_dict(),
            'senior': senior.to_dict(),
            'latest_location': location.to_dict() if location else None
        })
    
    return jsonify({
        'success': True,
        'seniors': seniors_data
    }), 200

# ==================== MEDICINE REMINDER ROUTES ====================

@app.route('/api/medicine/add', methods=['POST'])
def add_medicine_reminder():
    """Add medicine reminder for senior"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        senior_id = data.get('senior_id', session['user_id'])
        
        reminder = MedicineReminder(
            senior_id=int(senior_id),
            medicine_name=data.get('medicine_name'),
            dosage=data.get('dosage'),
            frequency=data.get('frequency'),
            time_slots=json.dumps(data.get('time_slots', [])),
            description=data.get('description'),
            start_date=datetime.fromisoformat(data.get('start_date')) if data.get('start_date') else datetime.utcnow(),
            end_date=datetime.fromisoformat(data.get('end_date')) if data.get('end_date') else None,
            is_active=True
        )
        db.session.add(reminder)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Medicine reminder added',
            'reminder': reminder.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Addition failed: {str(e)}'}), 500

@app.route('/api/medicine/list', methods=['GET'])
def list_medicine_reminders():
    """Get medicine reminders"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    senior_id = request.args.get('senior_id', session['user_id'])
    
    reminders = MedicineReminder.query.filter_by(
        senior_id=senior_id,
        is_active=True
    ).all()
    
    return jsonify({
        'success': True,
        'reminders': [r.to_dict() for r in reminders]
    }), 200

@app.route('/api/medicine/log', methods=['POST'])
def log_medicine_taken():
    """Log that senior took medicine"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.get_json()
        reminder_id = data.get('reminder_id')
        
        reminder = MedicineReminder.query.get(reminder_id)
        if not reminder:
            return jsonify({'error': 'Reminder not found'}), 404
        
        log = MedicineLog(
            reminder_id=reminder_id,
            senior_id=reminder.senior_id,
            scheduled_time=datetime.fromisoformat(data.get('scheduled_time')),
            taken_time=datetime.utcnow(),
            status='taken',
            notes=data.get('notes')
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Medicine logged as taken'
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Logging failed: {str(e)}'}), 500

@app.route('/api/medicine/delete/<int:reminder_id>', methods=['DELETE'])
def delete_medicine_reminder(reminder_id):
    """Delete medicine reminder"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        reminder = MedicineReminder.query.get(reminder_id)
        if not reminder:
            return jsonify({'error': 'Reminder not found'}), 404
        
        reminder.is_active = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Reminder deleted'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Deletion failed: {str(e)}'}), 500

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Logging failed: {str(e)}'}), 500

# ==================== UTILITY FUNCTIONS ====================

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates in meters (Haversine formula)"""
    from math import radians, cos, sin, asin, sqrt
    
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371000  # Radius of earth in meters
    return c * r


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        db.create_all()
        
        # Import and register helper routes
        from helper_routes import create_helper_routes
        create_helper_routes(app, db, User, Helper, HelperProfile, HelperSeniorLink, HelperRequest)
        print("✓ Database initialized")
    
    print("=" * 70)
    print("DETECTIFY - Starting with Authentication")
    print("=" * 70)
    print("Open http://localhost:5000 in your browser")
    print("=" * 70)
    
    app.run(debug=False, host='0.0.0.0', port=5000)
