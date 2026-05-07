<p align="center">
  <h1 align="center">🔍 DETECTIFY</h1>
  <p align="center"><b>Say It · See It · Sort It</b></p>
  <p align="center">
    AI-Powered Object Detection Suite for Senior Citizens & Caregivers
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF?style=for-the-badge&logo=yolo&logoColor=black" />
  <img src="https://img.shields.io/badge/OpenCV-4.8+-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" />
  <img src="https://img.shields.io/badge/TensorFlow-2.10+-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white" />
</p>

---

## 📖 About

**DETECTIFY** is an AI-driven assistive application designed to help **senior citizens** identify everyday objects through their camera. It combines multiple detection technologies — **YOLOv8 object detection**, **ML-based classification**, and **OCR (Optical Character Recognition)** — into a single, voice-assisted web platform.

The app also features a **Helper/Caregiver dashboard** that lets family members or healthcare workers monitor seniors remotely with real-time location tracking, safe zone alerts, and medicine reminder management.

---

## ✨ Features

### 🧓 For Senior Citizens
| Feature | Description |
|---------|-------------|
| **💊 Medicine Detection** | Scan pill/tablet images to identify medication name, dosage, batch & expiry (ML + OCR + Color fallback) |
| **💵 Currency Detection** | Identify Indian currency denominations (₹50 – ₹2000) via ML model, OCR, and color analysis |
| **📦 Object Detection** | Real-time general object detection powered by YOLOv8 (80+ COCO object classes) |
| **🔊 Voice Assistance** | Text-to-speech output reads detection results aloud (pyttsx3 + Web Speech API fallback) |
| **📜 Scan History** | Every scan is stored with image, result, confidence score & timestamp |
| **📊 Excel Export** | Export scan history to a formatted `.xlsx` spreadsheet |
| **🗺️ Location Tracking** | Share live location with assigned caregivers |

### 🩺 For Helpers / Caregivers
| Feature | Description |
|---------|-------------|
| **👥 Senior Linking** | Link to seniors via username with security-question verification |
| **📍 Live Location Map** | View senior's last known location on an interactive map |
| **🛡️ Safe Zones** | Define geofenced safe areas and receive alerts when a senior exits |
| **💊 Medicine Reminders** | Set & manage medication schedules for assigned seniors |
| **📋 Activity Logs** | Audit trail of all caregiver actions |
| **🔐 Separate Auth** | Independent helper login system with profile management |

---

## 🧠 Detection Pipeline

```
Image Input
    │
    ├──► ML Model (trained .pkl / .h5)
    │        ├── High confidence? → Return result
    │        └── Low confidence ──► OCR (Tesseract)
    │                                 ├── Found text? → Return result
    │                                 └── No text ──► Color-Based Fallback
    │
    └──► Color & Shape Analysis (always available)
              └── Return best-match result
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Flask 3.0, Flask-SQLAlchemy, Flask-CORS |
| **Database** | SQLite (`detectify.db` + `helpers.db`) |
| **Object Detection** | YOLOv8 (Ultralytics) |
| **ML Models** | scikit-learn (pickle), TensorFlow/Keras (h5) |
| **Computer Vision** | OpenCV 4.8+ |
| **OCR** | Tesseract via pytesseract |
| **Voice** | pyttsx3 (offline TTS), Web Speech API (browser) |
| **Frontend** | Vanilla HTML/CSS/JS, responsive design |
| **Maps** | Leaflet.js / Geolocation API |

---

## 📂 Project Structure

```
detectify-app/
├── app_auth.py              # Main Flask app (routes, models, detection logic)
├── ml_predictor.py          # ML prediction classes (Medication & Currency)
├── ocr_module.py            # OCR text extraction (Medicine & Currency)
├── helper_routes.py         # Caregiver API endpoints
├── run_app.py               # Application launcher
├── start_auth_server.py     # Auth-enabled server launcher
├── START_APP.bat            # Windows one-click startup
├── requirements.txt         # Python dependencies
├── package.json             # npm metadata
│
├── models/                  # Pre-trained ML weights
│   ├── yolov8n.pt           # YOLOv8 Nano (object detection)
│   ├── medication_model.pkl # Medication classifier
│   ├── currency_model.pkl   # Currency classifier
│   ├── medication_classes.json
│   └── currency_classes.json
│
├── templates/               # Jinja2 HTML templates
│   ├── index.html           # Main dashboard
│   ├── login.html           # Senior login page
│   ├── signup.html          # Registration page
│   ├── history.html         # Scan history viewer
│   ├── map.html             # Location tracking page
│   ├── helper-login.html    # Helper auth page
│   └── helper-dashboard.html# Caregiver dashboard
│
├── static/                  # Frontend assets
│   ├── style.css            # Main stylesheet
│   ├── script.js            # Dashboard JS logic
│   ├── app.js               # Core app JS
│   ├── map-style.css        # Map page styles
│   └── map-script.js        # Map page logic
│
├── scripts/                 # Utility scripts
│   ├── train_ml_models.py   # Train medication & currency models
│   ├── setup_ml_models.py   # Initialize model weights
│   ├── init_helpers_db.py   # Seed helper database
│   ├── export_users_to_excel.py
│   └── test_system.py       # System integration tests
│
├── docs/                    # Documentation
│   ├── INDEX.md
│   ├── QUICK_START.md
│   ├── AUTHENTICATION_GUIDE.md
│   ├── HELPER_ARCHITECTURE.md
│   ├── ML_MODEL_TRAINING_GUIDE.md
│   └── ... (13 guides)
│
├── instance/                # SQLite database files
├── uploads/                 # Uploaded scan images
└── data/                    # Training data directory
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **pip** (Python package manager)
- **Tesseract OCR** *(optional, for OCR features)* — [Download here](https://github.com/UB-Mannheim/tesseract/wiki)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Himanshi314/DETECTIFY.git
cd DETECTIFY/detectify-app

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Initialize the database
python start_auth_server.py
```

### Running the App

**Option 1 — Windows double-click:**
```
START_APP.bat
```

**Option 2 — Command line:**
```bash
python run_app.py
```

**Option 3 — With auto-browser open:**
```bash
python start_auth_server.py
```

Then open **http://localhost:5000** in your browser.

---

## 🔄 Updated Currency Model

> **📌 The updated currency detection model is available at:**  
> **🔗 [Indian-Currency-Detector](https://github.com/Himanshi314/Indian-currency-detector)**
>
> This repository contains the trained YOLO-based model for real-time Indian currency note detection. Download the latest weights and place them in the `models/` directory to upgrade detection accuracy.

---

## 🖥️ API Reference

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/login` | Senior login |
| `POST` | `/signup` | Register new account |
| `GET`  | `/logout` | Logout session |
| `GET`  | `/api/auth/check` | Check auth status |

### Detection
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/detect/medicine` | Detect medication from image |
| `POST` | `/api/detect/currency` | Detect currency denomination |
| `POST` | `/api/detect/object` | General YOLO object detection |

### History
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/history` | Get scan history |
| `GET`  | `/api/history/<id>` | Get specific scan |
| `DELETE` | `/api/history/delete/<id>` | Delete a scan |
| `POST` | `/api/history/clear` | Clear all history |

### Helper / Caregiver
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/helper-login` | Helper login |
| `POST` | `/helper-signup` | Helper registration |
| `GET`  | `/api/helper/profile` | Get helper profile |
| `PUT`  | `/api/helper/profile` | Update helper profile |
| `POST` | `/api/helper/link-senior` | Link to a senior |
| `GET`  | `/api/helper/seniors` | List linked seniors |
| `POST` | `/api/helper/set-home-location` | Set home location |
| `POST` | `/api/helper/set-safe-radius` | Add safe zone |
| `POST` | `/api/helper/add-medicine-reminder` | Add medicine reminder |

---

## 🧪 Testing

```bash
# Run the integration test suite
python scripts/test_system.py
```

---

## 📸 Screenshots

> *Coming soon — contributions welcome!*

---

## 🤝 Contributing

1. Fork the repository  
2. Create your feature branch (`git checkout -b feature/amazing-feature`)  
3. Commit your changes (`git commit -m 'Add amazing feature'`)  
4. Push to the branch (`git push origin feature/amazing-feature`)  
5. Open a Pull Request

---

## 📄 License

This project is for educational and assistive purposes.

---

## 👩‍💻 Author

**Himanshi**  
GitHub: [@Himanshi314](https://github.com/Himanshi314)

---

<p align="center">
  Made with ❤️ for senior citizens everywhere
</p>
