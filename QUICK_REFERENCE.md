# 🚀 DETECTIFY - QUICK REFERENCE GUIDE

## 📥 Installation (One-Time)

```bash
# 1. Open Terminal
cd c:\Users\KRRISH\OneDrive\Desktop\detectify-app

# 2. Install dependencies (if first time)
pip install -r requirements.txt

# 3. Start the app
python start_auth_server.py

# 4. Browser opens automatically → http://localhost:5000
```

---

## 👤 First-Time Setup

### Create Account
1. Click **"Sign up here"** on login page
2. Enter:
   - **Username**: Any name (3-20 characters)
   - **Email**: Your email
   - **Password**: 6+ characters
   - **Confirm**: Same password again
3. Click **"Create Account"**

### Login
1. Enter your credentials
2. Check **"Remember me"** (optional - stay logged 30 days)
3. Click **"Sign In"**

---

## 🔍 How to Use Detection

### Medicine Detection
```
1. Click button: 💊 MEDICINE
2. Select: Pill image from device
3. Wait: Processing... (< 1 second)
4. View: Medication name + Dosage
5. Auto-saved to history
```

### Currency Detection
```
1. Click button: 💰 CURRENCY
2. Select: Rupee note image
3. Wait: Analyzing... (< 1 second)
4. View: Denomination (₹10/100/500) + Total
5. Auto-saved to history
```

### Object Detection
```
1. Click button: 🎯 OBJECTS
2. Select: Any image
3. Wait: Detecting... (< 2 seconds)
4. View: All objects found with confidence %
5. Auto-saved to history
```

---

## 📊 Using History

### View All Scans
```
1. Click: 📊 HISTORY (top right)
2. See: All your detections
3. View: Statistics by type
4. Options:
   - Search by text
   - Filter by date
   - Filter by type
```

### View Scan Details
```
1. Click any scan in list
2. View: Original image
3. View: Full result
4. View: Confidence score
5. View: Exact timestamp
```

### Delete Scans
```
Option A - Delete one:
1. Find scan in list
2. Click delete icon (🗑️)
3. Confirm

Option B - Delete all:
1. Click "Clear All" button
2. Confirm in popup
```

---

## ⚙️ Common Tasks

### Logout
```
Click: LOGOUT (top right)
→ You'll be logged out
→ Next login requires credentials
```

### Check Scan History
```
Click: 📊 HISTORY
View: All detections with stats
Search: By keyword/date
Filter: By detection type
```

### View User Profile
```
See: Username in top left
Shows: "Logged in as: [Your Name]"
```

### Upload Different Image
```
1. Choose detection mode
2. Select new image
3. Previous image replaced
4. Processing starts automatically
```

---

## ❌ Troubleshooting

### App Won't Start
```bash
# Error: "Address in use"
# Solution: Port 5000 occupied
# Try: python start_auth_server.py
#      (Will auto-use different port)
```

### Can't Login
```
1. Clear browser cookies
   - Ctrl+Shift+Delete
   - Clear All Time
2. Close browser completely
3. Open fresh browser window
4. Try login again
```

### Image Upload Fails
```
Check:
✓ File is JPG or PNG
✓ File size < 16MB
✓ File is not corrupted

Fix: Try different image
```

### No Results Showing
```
1. Wait for processing (< 2s)
2. Check status message
3. Try larger/clearer image
4. Check browser console (F12)
```

### Database Error
```bash
# Clear database and restart:
rm instance/detectify.db
python start_auth_server.py
```

---

## 🧪 Testing Everything

### Run Automated Tests
```bash
python test_system.py

# Should show:
# ✓ Server running
# ✓ Auth working
# ✓ Detection working
# ✓ History working
# ✓ ALL TESTS PASSED
```

---

## 📱 Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Submit form |
| `F12` | Open Developer Console |
| `Ctrl+Shift+C` | Inspect Element |
| `Ctrl+R` | Refresh page |
| `Ctrl+Shift+Delete` | Clear cookies |

---

## 🎨 Customization

### Change Primary Color
```css
/* In static/style.css, find: */
--primary: #2563eb;

/* Change to your color, like: */
--primary: #ff5722;  /* Orange */
```

### Change App Port
```python
# In start_auth_server.py, change line 30:
app.run(debug=False, host='0.0.0.0', port=8080)  # from 5000
```

### Add New Detection Type
```python
# In app_auth.py, add:
@app.route('/api/detect/custom', methods=['POST'])
def detect_custom():
    # Your detection code here
    return jsonify({'success': True, 'result': 'Custom detection'})
```

---

## 📊 System Requirements

| Item | Required |
|------|----------|
| OS | Windows/Mac/Linux |
| Python | 3.7+ |
| RAM | 2GB minimum |
| Disk | 2GB for model |
| Browser | Modern (Chrome/Firefox/Safari/Edge) |
| Network | Required (first run to download model) |

---

## 📞 Quick Help

### Files You May Need

| File | Purpose | When to Use |
|------|---------|------------|
| `app_auth.py` | Main app logic | Check code |
| `start_auth_server.py` | Launcher | Start app |
| `requirements.txt` | Dependencies | Install packages |
| `README.md` | Full guide | Detailed help |
| `test_system.py` | Testing | Verify everything |
| `static/style.css` | Styling | Change look |
| `static/script.js` | Frontend | Modify behavior |

### Check Database

```bash
# See all users:
sqlite3 instance/detectify.db
sqlite> SELECT username, email FROM user;

# See all scans:
sqlite> SELECT scan_type, COUNT(*) FROM scan_history GROUP BY scan_type;

# Exit:
sqlite> .quit
```

---

## 🎯 Feature Checklist

### Each Feature Working?

```
Authentication:
☐ Can create account
☐ Can login
☐ Can logout
☐ Remember Me works

Detection:
☐ Medicine detection works
☐ Currency detection works
☐ Object detection works
☐ Results show confidence

History:
☐ Scans saved
☐ Can view history
☐ Can search scans
☐ Can delete scans

UI:
☐ Page loads fast
☐ Buttons respond
☐ Images preview
☐ Errors show clearly
```

---

## 🔒 Security Reminder

✅ Your passwords are hashed (not stored plain text)
✅ Each user sees only their scans
✅ 30-day auto-logout (unless unchecked Remember Me)
✅ All data in local SQLite database
✅ All transactions are secure

---

## 📈 Monitoring

### Check App is Running
```bash
# In new terminal:
curl http://localhost:5000/login
# Should show HTML (not error)
```

### Monitor Performance
```bash
# Terminal shows:
# - Server start/stop messages
# - Errors (if any)
# - Detection times
# - Database operations
```

---

## 🎉 Success Indicators

| Sign | Meaning |
|------|---------|
| ✅ Server starts in < 2s | App working |
| ✅ Login succeeds | Auth system working |
| ✅ Image uploads | Database working |
| ✅ Results show | Detection working |
| ✅ History shows scans | Persistence working |

---

## 🆘 Emergency Help

### App Crashed?
```bash
# 1. Close all terminals
# 2. Close browser
# 3. Wait 5 seconds
# 4. Run again:
python start_auth_server.py
```

### Can't Recover?
```bash
# Delete database and start fresh:
rm instance/detectify.db
python start_auth_server.py
# Create new account and try again
```

### Still Stuck?
```
1. Check README.md for detailed help
2. Check AUTHENTICATION_GUIDE.md for technical details
3. Run test_system.py to diagnose
4. Check browser console (F12) for errors
```

---

## 🚀 Pro Tips

1. **Faster Next Time**: Check "Remember me" to avoid logging in again
2. **Better Results**: Use clear, well-lit images
3. **Save History**: Periodically backup detectify.db
4. **Test Everything**: Run `python test_system.py` after updates
5. **Clean Database**: Delete history to start fresh

---

## 📅 Regular Maintenance

### Weekly
- [ ] Run test_system.py
- [ ] Check history isn't too large
- [ ] Verify app starts cleanly

### Monthly
- [ ] Backup detectify.db
- [ ] Review scan history
- [ ] Update requirements if needed

### Yearly
- [ ] Check for Python updates
- [ ] Review security practices
- [ ] Consider feature additions

---

## ✅ Checklist Before Using

```
Before first use:
☐ Python installed (python --version)
☐ Requirements installed (pip install -r requirements.txt)
☐ App starts (python start_auth_server.py)
☐ Browser opens to localhost:5000
☐ Can create account
☐ Can login
☐ Can detect with image

Before production use:
☐ All tests pass (python test_system.py)
☐ Database backup made
☐ Security understood
☐ Users trained
☐ Troubleshooting guide read
```

---

**Ready? Start with:**
```bash
python start_auth_server.py
```

**Questions? Check:**
- README.md - Full documentation
- QUICK_START.md - Quick setup
- AUTHENTICATION_GUIDE.md - Technical

**Happy detecting! 🎉**
