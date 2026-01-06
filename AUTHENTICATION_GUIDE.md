# DETECTIFY - User Authentication & History System
**Complete Setup Guide with Login, Registration & Scan History**

## 🎯 What's New

### User Authentication System
- ✅ **User Registration** - Create new accounts with validation
- ✅ **Secure Login** - Password hashing with werkzeug.security
- ✅ **Remember Me** - Stay logged in for 30 days
- ✅ **Session Management** - Secure session handling with Flask
- ✅ **Profile Dashboard** - View user information and statistics

### Scan History & Database
- ✅ **SQLite Database** - Persistent storage of all scans
- ✅ **Scan History** - View all past detections with timestamps
- ✅ **History Analytics** - Statistics dashboard with:
  - Total scans count
  - Medicine scans count
  - Currency scans count
  - Object detections count
- ✅ **Search & Filter** - Filter by type, date, or search text
- ✅ **Scan Details** - View original images with results
- ✅ **Delete Scans** - Remove individual scans or clear all history

### AI Detection Features
- 💊 **Medicine Detection** - Identify pills by shape and color
- 💰 **Currency Detection** - Recognize Indian currency notes (₹10, ₹100, ₹500)
- 🔍 **Object Detection** - YOLOv8-based real-time object detection
- 📊 **Confidence Scores** - Shows detection confidence percentage

---

## 🚀 Quick Start

### 1. Start the Server

```bash
python start_auth_server.py
```

The browser will automatically open to `http://localhost:5000`

### 2. Create Your Account

Click **"Sign up here"** and fill in:
- Username (unique)
- Email address
- Password (minimum 6 characters)
- Confirm password

### 3. Login to Dashboard

Use your credentials to sign in. Check **"Remember me for 30 days"** if desired.

### 4. Start Scanning

- Click **Medicine**, **Currency**, or **Objects** buttons
- Select an image from your device
- View results instantly
- Access **📊 History** to see all past scans

---

## 📁 File Structure

```
detectify-app/
├── app_auth.py                 # Main Flask app with authentication
├── start_auth_server.py        # Server startup script
├── templates/
│   ├── login.html             # Login & Signup page
│   ├── signup.html            # Standalone signup page
│   ├── history.html           # Scan history & analytics
│   └── index.html             # Main dashboard
├── static/
│   ├── style.css              # Dashboard styling
│   └── script.js              # Dashboard JavaScript
├── detectify.db               # SQLite database (auto-created)
└── uploads/                   # Temporary image storage
```

---

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

### Scan History Table
```sql
CREATE TABLE scan_history (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    scan_type VARCHAR(50),              -- 'medicine', 'currency', 'object'
    result TEXT,                        -- Detection result text
    image_data LONGBLOB,               -- Original image (binary)
    confidence FLOAT,                  -- Confidence percentage
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id)
)
```

---

## 🔐 Security Features

- **Password Hashing** - Uses werkzeug.security (Pbkdf2 + SHA256)
- **Session Security** - Secure Flask sessions with secret key
- **CSRF Protection** - Ready for CSRF tokens (can be added)
- **Input Validation** - Email and password validation
- **Authentication Check** - API endpoints verify user session
- **Auto-logout** - Sessions expire after 30 days (if Remember Me) or when browser closes

---

## 🎮 API Endpoints

### Authentication
```
POST   /login                    # User login
POST   /signup                   # User registration
GET    /logout                   # User logout
GET    /api/auth/check          # Check if logged in
```

### Detection
```
POST   /api/detect/medicine     # Detect medication
POST   /api/detect/currency     # Detect currency
POST   /api/detect/objects      # Detect objects with YOLO
```

### History
```
GET    /api/history             # Get all user scans
GET    /api/history/<id>        # Get scan details
DELETE /api/history/delete/<id> # Delete single scan
POST   /api/history/clear       # Delete all scans
```

---

## 📊 Example Users (After Signup)

Create test accounts:

**Account 1:**
- Username: `testuser`
- Email: `test@example.com`
- Password: `Test@123`

**Account 2:**
- Username: `demo`
- Email: `demo@example.com`
- Password: `Demo@123`

---

## 🛠️ Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'flask_sqlalchemy'"

**Solution:**
```bash
pip install flask-sqlalchemy
```

### Issue: Database locked error

**Solution:** Delete `detectify.db` and restart:
```bash
rm detectify.db
python start_auth_server.py
```

### Issue: "Address already in use" on port 5000

**Solution:** Change port in `start_auth_server.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use 5001 instead
```

### Issue: Scans not saved to history

**Ensure:**
- You're logged in (check session)
- Database file `detectify.db` exists in app folder
- SQLite is installed (usually included with Python)

---

## 📝 Usage Examples

### Login Page
1. Opens at http://localhost:5000
2. Toggle between "Sign In" and "Sign up" modes
3. Check "Remember me for 30 days" to stay logged in
4. Redirects to dashboard after successful login

### Dashboard
1. Shows current user (top right)
2. Three detection modes available
3. Results display in real-time
4. Click "📊 History" to view all scans

### History Page
- View all past detections
- Statistics cards show totals by type
- Filter by scan type or date
- Search within results
- Click scan to view full details with image
- Delete individual scans or clear all

---

## 🔄 Detection Flow

```
User Login → Dashboard → Select Mode → Upload Image 
  ↓
Image Processing (OpenCV) 
  ↓
AI Detection (YOLO/Analysis) 
  ↓
Result Display → Save to Database 
  ↓
Visible in History Page
```

---

## 📱 Responsive Design

- ✅ Works on Desktop browsers
- ✅ Mobile-friendly layout
- ✅ Touch-friendly buttons
- ✅ Responsive tables and grids

---

## 🚀 Performance

- Database queries optimized with indexing
- Image processing capped at 16MB
- Async JavaScript for smooth UI
- Lazy loading of history items (if needed)

---

## 📞 Support Features

- Input validation with helpful error messages
- Loading indicators for long operations
- Success/error notifications
- Responsive confirmation dialogs
- Graceful error handling

---

## 🎨 UI/UX Features

- Modern gradient design (Purple/Blue)
- Smooth animations and transitions
- Icons for better visual feedback
- Color-coded scan types
- Intuitive navigation
- Toast notifications for feedback

---

## ✨ Future Enhancements

- [ ] Email verification for signup
- [ ] Password reset functionality
- [ ] Multi-language support
- [ ] Dark mode toggle
- [ ] Export scan history as PDF/CSV
- [ ] Advanced analytics dashboard
- [ ] Real-time camera feed detection
- [ ] Mobile app version
- [ ] Cloud sync for accounts
- [ ] Sharing scan results

---

## 📚 Tech Stack

- **Backend:** Flask 3.1.2 with SQLAlchemy 2.0
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **AI/ML:** YOLOv8 (Ultralytics)
- **Image Processing:** OpenCV
- **Detection Tools:** Medicine (CV), Currency (CV), Objects (YOLO)

---

## ✅ Checklist

Before using in production:

- [ ] Change `SECRET_KEY` to a random value
- [ ] Enable HTTPS/SSL
- [ ] Set up proper logging
- [ ] Configure backup strategy for database
- [ ] Test with multiple user accounts
- [ ] Optimize model loading for faster startup
- [ ] Add rate limiting to API endpoints
- [ ] Set up monitoring/alerts
- [ ] Create database migration strategy
- [ ] Document any customizations

---

## 📄 License

This project is for educational and demonstration purposes.

---

**Enjoy using DETECTIFY with full user authentication and history tracking! 🎉**
