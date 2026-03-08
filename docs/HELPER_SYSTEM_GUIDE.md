# Helper Account & Senior Linking System

## Overview

The DETECTIFY application now includes a separate database system for managing Helper/Caregiver accounts and linking them with Senior Citizens. This comprehensive guide explains how to set up and use the new helper management features.

## What's New

### 1. **Separate Helpers Database** (`helpers.db`)
   - Independent database specifically for helper management
   - Contains helper profiles, credentials, and linking information
   - Keeps helper data separate from senior citizen data for security

### 2. **Helper Account Types**
   - **Professional Caregivers**: Nurses, certified caregivers with qualifications
   - **Family Members**: Sons, daughters, spouses, grandchildren
   - **Friends & Volunteers**: Community members assisting seniors

### 3. **Account Linking Features**
   - Helpers can search and link with senior citizens
   - Verification process to confirm relationship
   - Permission management for data access
   - Activity logging for security audit trail

## Database Structure

### Helpers Database Tables

#### 1. **helpers** (Main Helper Table)
```
Fields:
- id: Unique helper identifier
- username: Login username (unique)
- email: Email address (unique)
- password: Hashed password
- phone: Contact phone number
- full_name: Helper's full name
- profile_image: Profile picture (binary)
- is_verified: Verification status
- is_active: Account status
- created_at: Account creation timestamp
- updated_at: Last update timestamp
- last_login: Last login time
```

#### 2. **helper_profiles** (Extended Profile Information)
```
Fields:
- id: Profile ID
- helper_id: Reference to helper
- qualification: Professional qualification
- years_of_experience: Work experience
- specialization: Areas of expertise
- certifications: Professional certifications
- languages_spoken: Languages spoken
- availability: Working hours
- bio: Personal bio
- emergency_contact_name: Emergency contact
- emergency_contact_phone: Emergency phone
- address: Physical address
- city, state, zipcode: Location details
- average_rating: Rating from seniors (0-5)
- total_reviews: Number of reviews
- background_check_status: Verification status
- created_at: Profile creation time
- updated_at: Last update time
```

#### 3. **helper_senior_links** (Connection Table)
```
Fields:
- id: Link ID
- helper_id: Reference to helper
- senior_id: Reference to senior (from main DB)
- senior_username: Cached senior username
- senior_phone: Cached senior phone
- relationship_type: Type of relationship (Son, Nurse, etc.)
- responsibility_level: primary/secondary/backup
- status: pending/active/inactive
- is_primary: Is this the primary caregiver?
- Permissions:
  - can_access_location: Location tracking permission
  - can_access_health_data: Health data access
  - can_access_medicine_schedule: Medicine schedule access
  - can_receive_alerts: Alert notifications
- notes: Additional notes
- linked_at: When link was created
- activated_at: When link was activated
- deactivated_at: When link was deactivated
```

#### 4. **helper_activity_logs** (Audit Trail)
```
Fields:
- id: Log ID
- helper_id: Reference to helper
- action_type: Type of action (login, view_location, etc.)
- senior_id: Which senior was involved
- details: JSON details of action
- ip_address: Source IP address
- user_agent: Browser/client info
- created_at: Timestamp of action
```

#### 5. **helper_profiles** (Profile Details)
Additional qualifications and professional information

#### 6. **helper_requests** (Link Requests)
```
Fields:
- id: Request ID
- senior_id: Senior who made request
- helper_id: Helper being requested
- request_type: invite_helper/create_code
- invitation_code: Code for seniors to use
- code_expires_at: When code expires
- status: pending/accepted/rejected/expired
- message: Message from senior
- created_at: Request creation time
- responded_at: Response time
```

## Installation & Setup

### Step 1: Initialize Helpers Database

Run the initialization script:

```bash
python init_helpers_db.py
```

This will:
- Create the `helpers.db` file
- Set up all necessary tables
- Verify the database structure
- Display confirmation message

### Step 2: Verify Installation

Check that both databases exist:
- `detectify.db` - Main application database (seniors)
- `helpers.db` - Helpers database (new)

### Step 3: Start the Application

```bash
python run_app.py
```

The application will be available at `http://localhost:5000`

## User Workflows

### For New Helpers

#### Creating a Helper Account

1. Navigate to http://localhost:5000/helper-login
2. Click "Sign up here"
3. Fill in registration form:
   - Username (unique identifier)
   - Email address
   - Password (min 6 characters)
   - Phone number (optional)
4. Click "Create Account"
5. You'll be logged in and redirected to helper dashboard

#### Setting Up Your Profile

1. On helper dashboard, click "Edit Profile"
2. Fill in professional information:
   - Full name
   - Phone number
   - Qualification
   - Years of experience
   - Areas of specialization
   - Languages spoken
   - Availability/working hours
   - Bio/about yourself
   - Emergency contact information
3. Click "Save Profile"

### Linking with a Senior Citizen

#### Method 1: Direct Username Linking

1. On helper dashboard, click "Link New Senior"
2. Enter the senior citizen's username
3. Select your relationship (Son, Nurse, etc.)
4. Click "Find Senior"
5. Answer verification questions:
   - What is their email?
   - What is their phone?
   - What is their age?
6. On confirmation screen, review details
7. Click "Complete Linking"
8. Link request sent to senior for confirmation

#### Method 2: Invitation Code (Future)

Senior can generate invitation code and share with helper:
1. Senior generates code in their dashboard
2. Helper enters code during linking
3. Automatic verification and activation

### For Senior Citizens

#### Approving Helper Links

When a helper requests to link:

1. Senior receives notification
2. Navigate to "Manage Helpers" section
3. Review helper profile and details
4. Confirm relationship and permissions
5. Click "Approve" or "Reject"

#### Viewing Connected Helpers

1. Go to "My Helpers" section
2. See list of all connected helpers
3. View their qualifications and details
4. Manage permissions for each helper

## API Endpoints

### Helper Authentication

- **POST** `/helper-login` - Login helper
- **POST** `/helper-signup` - Create helper account
- **GET** `/helper-logout` - Logout helper

### Helper Profile Management

- **GET** `/api/helper/profile` - Get helper's profile
- **PUT** `/api/helper/profile` - Update helper's profile

### Senior Linking

- **POST** `/api/helper/link-senior` - Link to a senior
  ```json
  {
    "senior_username": "john_doe",
    "relationship_type": "Son",
    "responsibility_level": "primary"
  }
  ```

- **GET** `/api/helper/seniors` - Get list of assigned seniors

- **GET** `/api/helper/pending-links` - Get pending link requests

- **DELETE** `/api/helper/unlink-senior/<link_id>` - Remove senior link

- **PUT** `/api/helper/update-permissions/<link_id>` - Update permissions
  ```json
  {
    "can_access_location": true,
    "can_access_health_data": true,
    "can_access_medicine_schedule": true,
    "can_receive_alerts": true,
    "responsibility_level": "primary"
  }
  ```

### Verification

- **POST** `/api/helper/verify-senior` - Get senior verification questions
- **POST** `/api/helper/verify-answer` - Submit verification answer

### Activity & Logs

- **GET** `/api/helper/activity-log` - Get helper's activity logs

## Permissions & Access Control

### Helper Permissions

Helpers can be granted access to:

1. **Location Tracking** (`can_access_location`)
   - View senior's current location
   - Access location history
   - Set safe zones

2. **Health Data** (`can_access_health_data`)
   - View medical history
   - Access emergency contacts
   - View health records

3. **Medicine Schedule** (`can_access_medicine_schedule`)
   - View medicine reminders
   - Track medicine adherence
   - Update dosages

4. **Alerts & Notifications** (`can_receive_alerts`)
   - Location alerts when senior leaves safe zone
   - Health alerts
   - Emergency notifications

### Responsibility Levels

- **Primary**: Main caregiver, full access
- **Secondary**: Supporting caregiver, limited access
- **Backup**: Backup caregiver, minimal access

## Security Features

### Verification Process

When linking, helpers must verify they know the senior:
- Email verification
- Phone verification
- Age verification
- Custom security questions (future)

### Activity Logging

All helper actions are logged:
- Login/logout events
- Data access (location, health, medicine)
- Profile changes
- Linking/unlinking actions
- IP address and browser info tracked

### Access Control

- Sessions timeout after 30 days (configurable)
- Password hashing with Werkzeug
- SQL injection protection via SQLAlchemy ORM
- CSRF protection (to be added)

## Frontend Components

### New Templates

1. **helper-login.html**
   - Helper login and signup interface
   - Green theme (distinguishes from senior interface)

2. **helper-dashboard.html**
   - Main helper dashboard
   - Statistics display
   - Senior management
   - Profile editing
   - Linking workflow

### New JavaScript Features

- Form validation
- Real-time linking workflow
- Verification step handling
- Activity tracking
- Permission management UI

## Backend Files

### New Python Files

1. **helpers_db.py**
   - Defines all helper database models
   - SQLAlchemy ORM definitions
   - Relationship configurations

2. **helper_routes.py**
   - All helper API endpoints
   - Authentication decorators
   - Link management logic
   - Verification handlers

3. **init_helpers_db.py**
   - Database initialization script
   - Table creation
   - Schema verification

### Modified Files

1. **app_auth.py**
   - Added helpers database import and initialization
   - Updated helper-app route
   - Configuration for dual databases
   - Import of helper routes

## Troubleshooting

### Issue: "Helper not found" during linking

**Solution**: Ensure:
- Helper is logged in (session exists)
- Senior username is exactly correct
- Senior account exists and is active

### Issue: Verification answers not matching

**Solution**:
- Enter exact values (case-sensitive for email)
- Use format senior used during signup
- Check for leading/trailing spaces

### Issue: Database file not created

**Solution**:
- Run `python init_helpers_db.py` again
- Check file permissions in app directory
- Ensure no read-only restrictions

### Issue: Can't login after linking

**Solution**:
- Clear browser cookies/cache
- Ensure link is activated (not pending)
- Check that senior approved the link

## Future Enhancements

- [ ] Invitation code system for easier linking
- [ ] Helper ratings and reviews system
- [ ] Background check integration
- [ ] Multiple language support in UI
- [ ] Helper availability calendar
- [ ] Integration with health apps (Apple Health, Google Fit)
- [ ] SMS notifications for helpers
- [ ] Push notifications for mobile apps
- [ ] Helper-to-helper communication
- [ ] Document upload for certifications

## Support & Documentation

For issues or questions:
1. Check the API endpoint documentation above
2. Review helper dashboard UI tooltips
3. Check activity logs for errors
4. Consult security audit trail

## Quick Reference

### Helper Dashboard Buttons

- **Link New Senior** - Start the linking workflow
- **Edit Profile** - Update helper information
- **View All** - See complete senior list
- **View** - See senior details
- **Unlink** - Remove senior from helper's list

### Status Indicators

- 🟢 **Active** - Link is active and approved
- 🟡 **Pending** - Awaiting senior confirmation
- ⚫ **Inactive** - Link has been deactivated

---

**Version**: 1.0  
**Last Updated**: January 2026  
**Created for**: DETECTIFY Application
