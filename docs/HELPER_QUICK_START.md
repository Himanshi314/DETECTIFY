# HELPER SYSTEM - QUICK START GUIDE

## What's New?

A complete **Helper Management System** with:
✅ Separate helpers database (`helpers.db`)  
✅ Helper account creation and login  
✅ Helper profile management  
✅ Senior citizen linking workflow  
✅ Verification system for security  
✅ Permission management  
✅ Activity logging for auditing  

---

## Quick Setup (2 minutes)

### 1. Initialize Helpers Database
```bash
python init_helpers_db.py
```

Expected output:
```
✓ Main database tables created
✓ Helpers database tables created
✓ Database initialization completed successfully!
```

### 2. Start Application
```bash
python run_app.py
```

---

## Creating Your First Helper Account

### Step 1: Access Helper Login
- Go to: `http://localhost:5000/helper-login`
- You'll see the green helper interface

### Step 2: Sign Up
1. Click **"Sign up here"**
2. Fill in:
   - **Username**: Choose unique name (e.g., `john_nurse`)
   - **Email**: Your email address
   - **Password**: Secure password (min 6 chars)
   - **Phone**: Optional
3. Click **"Create Account"**

### Step 3: Complete Profile
After login, on the dashboard:
1. Click **"Edit Profile"** button
2. Fill in:
   - Full Name
   - Qualification (e.g., "Registered Nurse")
   - Years of Experience
   - Specialization
   - Languages
   - Availability
   - Bio
3. Click **"Save Profile"**

---

## Linking with a Senior Citizen

### What You Need
- Senior citizen's **username** (ask them)
- Know their email, phone, and age for verification

### Linking Steps

#### 1. Open Link Modal
On helper dashboard, click: **"Link New Senior"**

#### 2. Step 1: Find Senior
- Enter senior's username
- Select your relationship (Son, Nurse, Caregiver, etc.)
- Click **"Find Senior"**

#### 3. Step 2: Verify Identity
Answer these questions to prove you know the senior:
- What is their email?
- What is their phone?
- What is their age?

Click **"Verify Answers"** when done

#### 4. Step 3: Confirm
Review the details:
- Senior's username
- Your relationship type
- Click **"Complete Linking"**

**Status**: Request sent to senior for approval

---

## Senior Approves the Link

### Senior's Dashboard
Senior citizen will see:
- Notification of helper link request
- Helper's profile and qualifications
- Option to **Approve** or **Reject**

Once approved:
✅ Link becomes **Active**  
✅ Helper can see senior in their list  
✅ Permissions are enabled  

---

## What Helpers Can Do Once Linked

Once a senior approves the link, helpers can:

### View Seniors
- See list of assigned seniors
- View their contact info
- Check relationship type
- Monitor link status

### Manage Permissions
For each senior, control what helper can access:
- 📍 **Location Tracking** - View current and historical locations
- 🏥 **Health Data** - Access medical information
- 💊 **Medicine Schedule** - View and manage medicine reminders
- 🔔 **Alerts** - Receive notifications about the senior

### Edit Profile
Update helper information anytime:
- Qualifications
- Specialization
- Availability
- Languages
- Bio/About section

### Unlink Seniors
Remove a senior from helper's list (if needed)

---

## Database Files

### Two Separate Databases

**Main Database** (`detectify.db`):
- Senior citizen accounts
- Scan history
- Medical records
- Location data

**Helper Database** (`helpers.db`):
- Helper accounts
- Helper profiles
- Link information
- Activity logs
- Verification records

---

## API Endpoints for Developers

### Helper Authentication
```
POST   /helper-login           - Login
POST   /helper-signup          - Register
GET    /helper-logout          - Logout
```

### Profile Management
```
GET    /api/helper/profile     - Get profile
PUT    /api/helper/profile     - Update profile
```

### Senior Linking
```
POST   /api/helper/link-senior           - Link to senior
GET    /api/helper/seniors               - Get assigned seniors
GET    /api/helper/pending-links         - Get pending requests
DELETE /api/helper/unlink-senior/<id>    - Unlink senior
PUT    /api/helper/update-permissions    - Update permissions
```

### Verification
```
POST   /api/helper/verify-senior   - Get verification questions
POST   /api/helper/verify-answer    - Submit answer
```

### Activity
```
GET    /api/helper/activity-log    - Get activity logs
```

---

## Frontend Files

### New Templates
- `templates/helper-login.html` - Login/signup for helpers
- `templates/helper-dashboard.html` - Main helper interface

### New JavaScript Features
- Multi-step linking workflow
- Real-time verification
- Profile management forms
- Senior list management
- Permission controls

---

## Backend Files

### New Python Modules

**`helpers_db.py`**
- Helper database models
- SQLAlchemy definitions
- Relationship configurations

**`helper_routes.py`**
- API endpoints
- Link management logic
- Verification handlers

**`init_helpers_db.py`**
- Database initialization
- Schema setup

### Modified Files

**`app_auth.py`**
- Added helpers database support
- Updated helper routes
- Imported helper system

---

## Key Features

### 🔒 Security
- **Verification System**: Confirm identity through Q&A
- **Activity Logging**: Track all helper actions with IP and browser
- **Permission Granularity**: Control exactly what each helper can access
- **Session Management**: 30-day session timeout

### 👥 Relationship Types
- Family: Son, Daughter, Spouse, Grandson, Granddaughter
- Professional: Nurse, Caregiver, Friend, Other

### 📊 Responsibility Levels
- **Primary**: Main caregiver (full access)
- **Secondary**: Supporting caregiver
- **Backup**: Emergency backup

### 📱 Dashboard Stats
- Active seniors count
- Pending requests count
- Helper rating/reviews

---

## Troubleshooting

### Can't find senior?
✓ Check username spelling (exact match required)  
✓ Ensure senior account is active  
✓ Ask senior for their exact username  

### Verification failing?
✓ Double-check email, phone, age  
✓ Use exact format senior used during signup  
✓ Remove spaces before/after answers  

### Link not activating?
✓ Senior needs to approve request first  
✓ Check pending links section  
✓ Wait for senior to visit their dashboard  

### Database errors?
✓ Run `python init_helpers_db.py` again  
✓ Check file permissions  
✓ Restart the application  

---

## Test Account Workflow

### Create Test Helper
1. Go to `http://localhost:5000/helper-login`
2. Sign up: **testhelper** / **test@email.com** / **password123**
3. Add profile details

### Create Test Senior (if needed)
1. Go to `http://localhost:5000`
2. Sign up: **testsenior** / **senior@email.com** / **password123**
3. Add profile details (age 75, phone 555-1234)

### Link Them
1. Login as helper
2. Click "Link New Senior"
3. Enter: `testsenior`
4. Answer: email, phone, age
5. Complete linking

### Approve Link (Senior)
1. Login as senior
2. See notification of helper request
3. Approve the link
4. Helper link becomes active!

---

## Next Steps

1. ✅ Run `python init_helpers_db.py`
2. ✅ Start `python run_app.py`
3. ✅ Create helper account at `http://localhost:5000/helper-login`
4. ✅ Complete helper profile
5. ✅ Link with a senior citizen
6. ✅ Manage permissions and seniors

---

## Support

For detailed documentation, see:
- **HELPER_SYSTEM_GUIDE.md** - Complete system documentation
- **README.md** - General application info

**Questions?** Check the helper dashboard help tooltips!

---

**DETECTIFY Helper System v1.0**  
Ready to help seniors stay safe and connected! 🚀
