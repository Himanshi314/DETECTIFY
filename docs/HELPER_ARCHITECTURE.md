# DETECTIFY HELPER SYSTEM - ARCHITECTURE & DATA FLOW

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          DETECTIFY APP                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────┐          ┌──────────────────────┐         │
│  │  SENIOR INTERFACE    │          │  HELPER INTERFACE    │         │
│  │  (Blue Theme)        │          │  (Green Theme)       │         │
│  │                      │          │                      │         │
│  │ • Object Detection   │          │ • Profile Mgmt       │         │
│  │ • Currency Scan      │          │ • Link Seniors       │         │
│  │ • Medicine Tracking  │          │ • View Assignments   │         │
│  │ • Location Tracking  │          │ • Manage Perms       │         │
│  └──────────┬───────────┘          └──────────┬───────────┘         │
│             │                                  │                     │
│             ▼                                  ▼                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │              Flask Application (app_auth.py)                │   │
│  │                                                              │   │
│  │  • Authentication routes                                   │   │
│  │  • Helper routes (from helper_routes.py)                   │   │
│  │  • Session management                                      │   │
│  │  • API endpoints                                           │   │
│  └──────────┬──────────────────────────────┬───────────────────┘   │
│             │                              │                       │
└─────────────┼──────────────────────────────┼───────────────────────┘
              │                              │
              ▼                              ▼
    ┌──────────────────┐        ┌──────────────────┐
    │  detectify.db    │        │   helpers.db     │
    │  (Main Database) │        │ (Helper Database)│
    │                  │        │                  │
    │  Tables:         │        │  Tables:         │
    │  • user          │        │  • helpers       │
    │  • scan_history  │        │  • helper_profiles
    │  • location      │        │  • helper_senior_links
    │  • safe_zone     │        │  • helper_activity_logs
    │  • medicine_*    │        │  • helper_requests
    │  • alerts        │        │                  │
    └──────────────────┘        └──────────────────┘
```

---

## Helper Linking Workflow

```
┌─────────────────────────────────────────────────────────────────────┐
│                   HELPER LINKING WORKFLOW                           │
└─────────────────────────────────────────────────────────────────────┘

STEP 1: INITIATE
┌──────────────────┐
│  Helper Dashboard │
│                   │
│ Click:            │
│ "Link New Senior" │
└────────┬──────────┘
         │
         ▼
┌──────────────────────────┐
│ Link Modal Opens         │
│ Step 1: Find Senior      │
│                          │
│ Input Fields:            │
│ • Senior Username        │
│ • Relationship Type      │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Search Senior in User Database   │
│ (from detectify.db)              │
└────────┬───────────────────────┬─┘
         │                       │
    Found?                   Not Found?
         │                       │
         ▼                       ▼
    Continue           Show Error Message
         │
         ▼

STEP 2: VERIFY
┌──────────────────────────┐
│ Step 2: Verify Identity  │
│                          │
│ Security Questions:      │
│ 1. What's their email?   │
│ 2. What's their phone?   │
│ 3. What's their age?     │
│                          │
│ Helper enters answers    │
└────────┬─────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Validate Answers                 │
│ Against Senior Data              │
└────────┬───────────────────────┬─┘
         │                       │
    All Valid?              Some Invalid?
         │                       │
         ▼                       ▼
    Continue           Highlight Errors
         │               Ask Again
         ▼

STEP 3: CONFIRM
┌──────────────────────────────────┐
│ Step 3: Confirmation             │
│                                  │
│ Summary:                         │
│ • Senior: [username]            │
│ • Relationship: [type]           │
│ • Status: Pending Approval       │
│                                  │
│ Button: "Complete Linking"       │
└────────┬────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Create HelperSeniorLink Record   │
│ Status: "pending"                │
│ Store in helpers.db              │
│                                  │
│ Create HelperRequest Record      │
│ For senior approval              │
└────────┬───────────────────────┬─┘
         │                       │
         ▼                       ▼
  Success Message        Error Handling
  "Request Sent!"        Show error details
         │
         ▼
┌──────────────────────────────────┐
│ Helper Dashboard Refreshes       │
│ New link shows in Pending Links  │
│ Count increments                 │
└──────────────────────────────────┘

STEP 4: SENIOR APPROVAL (Senior Side)
┌──────────────────────────────────┐
│ Senior Receives Notification     │
│                                  │
│ Senior Dashboard Shows:          │
│ • Helper profile request         │
│ • Helper qualifications          │
│ • Request to approve/reject      │
│                                  │
│ Senior clicks: "Approve"         │
└────────┬────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Update HelperSeniorLink          │
│ Status: "active"                 │
│ Set activated_at timestamp       │
│ Grant permissions                │
└────────┬───────────────────────┬─┘
         │                       │
         ▼                       ▼
   Both Dashboards         Notifications
   Show Active Link        Sent to Helper
         │
         ▼
┌──────────────────────────────────┐
│ LINKING COMPLETE ✓               │
│ Helper can now:                  │
│ • View senior info               │
│ • Access permitted data          │
│ • Receive notifications          │
│ • Manage care tasks              │
└──────────────────────────────────┘
```

---

## Database Relationships

```
helpers.db (Helpers Database)
════════════════════════════════════════════════════════════════

┌─────────────────┐
│    helpers      │  (Helper Accounts)
├─────────────────┤
│ id (PK)         │
│ username (U)    │◄─────────────────┐
│ email (U)       │                  │
│ password        │                  │
│ phone           │                  │
│ full_name       │                  │
│ is_verified     │                  │
│ is_active       │                  │
│ created_at      │                  │
│ updated_at      │                  │
│ last_login      │                  │
└─────────────────┘                  │
        │1                           │
        │ 1:1                        │
        │                            │
        ▼ 1                          │
┌──────────────────────┐             │
│ helper_profiles      │             │
├──────────────────────┤             │
│ id (PK)              │             │
│ helper_id (FK) ◄─────┘             │
│ qualification        │             │
│ years_of_experience  │             │
│ specialization       │             │
│ certifications (JSON)│             │
│ languages (JSON)     │             │
│ bio                  │             │
│ average_rating       │             │
│ total_reviews        │             │
│ created_at           │             │
└──────────────────────┘             │
                                     │
        │ 1:N                        │
        │                            │
        ▼ N                          │
┌────────────────────────┐           │
│ helper_senior_links    │           │
├────────────────────────┤           │
│ id (PK)                │           │
│ helper_id (FK) ◄───────┼───────────┘
│ senior_id (FK to main) │
│ relationship_type      │
│ responsibility_level   │
│ status                 │
│ is_primary             │
│ can_access_location    │
│ can_access_health      │
│ can_access_medicine    │
│ can_receive_alerts     │
│ notes                  │
│ linked_at              │
│ activated_at           │
│ created_at             │
└────────────────────────┘
        ▲
        │ Referenced by
        │ helper_requests
        │
┌────────────────────────┐
│ helper_requests        │
├────────────────────────┤
│ id (PK)                │
│ senior_id (FK to main) │
│ helper_id (FK) ─────┐  │
│ request_type       │  │
│ invitation_code    │  │
│ status             │  │
│ created_at         │  │
└────────────────────┘  │
                        │
        ┌───────────────┘
        │ Can reference
        ▼
┌────────────────────────┐
│ helper_activity_logs   │
├────────────────────────┤
│ id (PK)                │
│ helper_id (FK) ────────┘
│ action_type            │
│ senior_id (FK to main) │
│ details (JSON)         │
│ ip_address             │
│ user_agent             │
│ created_at             │
└────────────────────────┘
```

---

## Permission Model

```
┌──────────────────────────────────────────────────────────────┐
│           HELPER PERMISSIONS PER SENIOR LINK                 │
└──────────────────────────────────────────────────────────────┘

HelperSeniorLink Record Contains:
┌────────────────────────────────────────────────────────────┐
│ Link Properties                                            │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  🔗 Relationship Information                              │
│  ├─ helper_id                                             │
│  ├─ senior_id                                             │
│  ├─ relationship_type (Son, Nurse, etc.)                  │
│  └─ is_primary (boolean)                                  │
│                                                            │
│  🔐 Permissions                                           │
│  ├─ can_access_location ───────→ View current location   │
│  │                               View location history    │
│  │                               Set safe zones           │
│  │                               Get alerts               │
│  │                                                        │
│  ├─ can_access_health_data ───→ View medical history    │
│  │                               View emergency contacts  │
│  │                               View health records      │
│  │                                                        │
│  ├─ can_access_medicine_schedule → View medicine list    │
│  │                                 Track adherence       │
│  │                                 Update dosages        │
│  │                                                        │
│  └─ can_receive_alerts ────────→ Location alerts        │
│                                  Health alerts          │
│                                  Emergency notifications│
│                                                            │
│  📊 Responsibility Level                                  │
│  ├─ "primary"    → Full access, main caregiver           │
│  ├─ "secondary"  → Limited access, supporting care       │
│  └─ "backup"     → Minimal access, emergency only        │
│                                                            │
│  ⏱️  Status                                                │
│  ├─ "pending"   → Awaiting senior confirmation          │
│  ├─ "active"    → Approved and accessible               │
│  └─ "inactive"  → Deactivated/removed                   │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
REQUEST FROM HELPER
        │
        ▼
┌──────────────────┐
│ Flask Route      │
│ (helper_routes)  │
└────────┬─────────┘
         │
         ▼
┌──────────────────────────────────┐
│ Check Authentication             │
│ @helper_login_required           │
│ Check session['user_id']         │
│ Check session['role'] == 'helper'│
└────────┬─────────────────────────┘
         │
    Not Auth?           Yes
         │                │
         ▼                ▼
    401 Error    ┌───────────────┐
                 │ Get helper    │
                 │ from helpers_db
                 └───────┬───────┘
                         │
                         ▼
                 ┌──────────────────┐
                 │ Query helper_db  │
                 │ Access tables:   │
                 │ • helpers        │
                 │ • helper_profiles│
                 │ • links          │
                 │ • activity_logs  │
                 └────────┬─────────┘
                          │
                          ▼
         ┌────────────────────────────────┐
         │ May also access detectify.db   │
         │ For:                           │
         │ • User (senior) info           │
         │ • Location data                │
         │ • Medicine reminders           │
         └────────┬─────────────────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Build Response     │
         │ to_dict() calls    │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Return JSON API    │
         │ Response           │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ JavaScript         │
         │ Processes response │
         │ Updates UI         │
         └────────────────────┘
```

---

## File Organization

```
detectify-app/
├── 📄 app_auth.py                    ← MODIFIED (imports helpers_db)
├── 📄 helpers_db.py                  ← NEW (helper models)
├── 📄 helper_routes.py               ← NEW (API endpoints)
├── 📄 init_helpers_db.py             ← NEW (setup script)
├── 📄 run_app.py                     ← Existing (launcher)
│
├── templates/
│   ├── helper-login.html             ← Existing (signup/login)
│   ├── helper-dashboard.html         ← NEW (main interface)
│   ├── index.html                    ← Existing (senior)
│   ├── login.html                    ← Existing (senior)
│   └── ...
│
├── static/
│   ├── style.css                     ← Existing
│   ├── script.js                     ← Existing
│   └── ...
│
├── 📖 HELPER_SYSTEM_GUIDE.md        ← NEW (complete docs)
├── 📖 HELPER_QUICK_START.md         ← NEW (quick start)
├── 📖 HELPER_IMPLEMENTATION_SUMMARY.md ← NEW (changes made)
│
├── 📊 detectify.db                   ← Existing (main DB)
└── 📊 helpers.db                     ← NEW (helper DB)
```

---

## Sequence Diagram: Linking Process

```
HELPER                          SYSTEM                          SENIOR
│                                │                                │
├─ Click "Link New Senior"       │                                │
│                                │                                │
├─ Enter senior username ───────→│                                │
│                                │                                │
│←──── Find in User table ───────→│                                │
│                                │                                │
├─ Answer security questions ───→│                                │
│                                │                                │
│←──── Verify answers ───────────→│                                │
│                                │                                │
├─ Complete linking ────────────→│                                │
│                                │                                │
│←───── Create link record ──────→│                                │
│                                │                                │
│                                │─ Create request ───────────→│
│                                │                                │
│                                │                                │
│ [Link Status: PENDING]         │  [See notification]         │
│                                │                                │
│                                │←─ Click "Approve" ───────────│
│                                │                                │
│                                │─ Update link status ───────→│
│                                │                                │
│ [Refresh dashboard]            │                                │
│ [Link Status: ACTIVE]          │                                │
│                                │                                │
│ Can now:                       │                                │
│ • View senior info            │                                │
│ • Access permitted data       │                                │
│ • Receive alerts              │                                │
│                                │                                │
```

---

## Key Design Decisions

### 1. Separate Database for Helpers
**Why**: 
- Security isolation (separate credentials storage)
- Scalability (independent scaling if needed)
- Clean data separation (helpers ≠ seniors)

### 2. Verification System
**Why**:
- Confirms helper knows the senior
- Prevents unauthorized linking
- Security audit trail
- Matches personal data before activation

### 3. Status-Based Links
**Why**:
- Gradual approval process
- Audit trail of when links were activated
- Can deactivate without deleting history
- Clear permission states

### 4. Permission Flags
**Why**:
- Granular control per helper per senior
- Different access levels possible
- Senior maintains control
- Can be updated without relinking

### 5. Activity Logging
**Why**:
- Security audit trail
- Compliance/regulatory requirements
- Track helper actions
- IP and browser tracking for security
- Helps with investigations

---

## Integration Points

### With Main Database (detectify.db)
- Helper queries User table for seniors
- Helper can access SeniorLocation for tracking
- Helper can view SafeZone definitions
- Helper can see MedicineReminder records
- Helper can view LocationAlert records

### Authentication Flow
- Helpers use Flask sessions (same as seniors)
- Different role indicator: `session['role'] == 'helper'`
- Separate login/logout endpoints
- Login counts are tracked separately

### Notification System (Future)
- Can query helper_requests for pending approvals
- Can send alerts to helper from HelperActivityLog
- Can track alert delivery status

---

## Security Layer

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                          │
└─────────────────────────────────────────────────────────────┘

LAYER 1: AUTHENTICATION
├─ Password hashing (Werkzeug)
├─ Session token (Flask session)
├─ Session timeout (30 days)
└─ Decorator: @helper_login_required

LAYER 2: IDENTITY VERIFICATION
├─ Email verification
├─ Phone verification
├─ Age verification
├─ Custom questions (extensible)
└─ Answer validation against stored data

LAYER 3: AUTHORIZATION
├─ Link status checks (must be "active")
├─ Permission flags (can_access_*)
├─ Responsibility level checks
└─ Senior approval required

LAYER 4: AUDIT TRAIL
├─ Activity logging
├─ IP address tracking
├─ User agent tracking
├─ Timestamp on all actions
├─ Senior association for context
└─ Queryable history

LAYER 5: DATA PROTECTION
├─ SQL injection prevention (SQLAlchemy ORM)
├─ Foreign key constraints
├─ Cascading deletes
├─ Password hashing in transit
└─ Separate database isolation
```

---

**Version**: 1.0  
**Date**: January 6, 2026  
**Architecture Type**: Multi-database SQLAlchemy with Session-based Auth
