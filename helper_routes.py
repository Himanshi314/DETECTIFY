#!/usr/bin/env python3
"""
Helper Routes Module - API endpoints for helper-senior linking
Handles helper profile management and account linking
"""

from flask import request, jsonify, session
from datetime import datetime, timedelta
from functools import wraps
import secrets
import string

def create_helper_routes(app, db, User, Helper, HelperProfile, HelperSeniorLink, HelperRequest):
    """
    Create all helper-related routes
    This function should be called after app initialization
    """
    
    # ==================== AUTHENTICATION HELPERS ====================
    
    def helper_login_required(f):
        """Decorator to require helper login"""
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session or session.get('role') != 'helper':
                return jsonify({'success': False, 'message': 'Helper login required'}), 401
            return f(*args, **kwargs)
        return decorated_function
    
    # ==================== HELPER PROFILE ROUTES ====================
    
    @app.route('/api/helper/profile', methods=['GET'])
    @helper_login_required
    def get_helper_profile():
        """Get current helper's profile"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            
            return jsonify({
                'success': True,
                'helper': helper.to_dict(),
                'profile': profile.to_dict() if profile else {}
            }), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/profile', methods=['PUT'])
    @helper_login_required
    def update_helper_profile():
        """Update helper's profile"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            data = request.get_json()
            
            # Update helper basic info
            if 'full_name' in data:
                helper.full_name = data['full_name']
            if 'phone' in data:
                helper.phone = data['phone']
            
            # Update or create profile
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            if not profile:
                profile = HelperProfile(helper_id=helper.id)
                db.session.add(profile)
            
            if 'qualification' in data:
                profile.qualification = data['qualification']
            if 'years_of_experience' in data:
                profile.years_of_experience = data['years_of_experience']
            if 'specialization' in data:
                profile.specialization = data['specialization']
            if 'certifications' in data:
                profile.certifications = json.dumps(data['certifications'])
            if 'languages_spoken' in data:
                profile.languages_spoken = json.dumps(data['languages_spoken'])
            if 'availability' in data:
                profile.availability = data['availability']
            if 'bio' in data:
                profile.bio = data['bio']
            if 'emergency_contact_name' in data:
                profile.emergency_contact_name = data['emergency_contact_name']
            if 'emergency_contact_phone' in data:
                profile.emergency_contact_phone = data['emergency_contact_phone']
            if 'address' in data:
                profile.address = data['address']
            if 'city' in data:
                profile.city = data['city']
            if 'state' in data:
                profile.state = data['state']
            if 'zipcode' in data:
                profile.zipcode = data['zipcode']
            
            db.session.commit()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Profile updated successfully',
                'profile': profile.to_dict()
            }), 200
        except Exception as e:
            db.session.rollback()
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    # ==================== HELPER-SENIOR LINKING ROUTES ====================
    
    @app.route('/api/helper/link-senior', methods=['POST'])
    @helper_login_required
    def link_helper_to_senior():
        """
        Link helper to a senior citizen
        Senior must provide their username and confirmation
        """
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            data = request.get_json()
            senior_username = data.get('senior_username', '').strip()
            relationship_type = data.get('relationship_type', 'Caregiver')
            responsibility_level = data.get('responsibility_level', 'secondary')
            
            if not senior_username:
                return jsonify({'success': False, 'message': 'Senior username required'}), 400
            
            # Find senior in main database
            senior = User.query.filter_by(username=senior_username, role='senior').first()
            if not senior:
                return jsonify({'success': False, 'message': 'Senior citizen not found'}), 404
            
            # Check if link already exists
            existing_link = HelperSeniorLink.query.filter_by(
                helper_id=helper.id,
                senior_id=senior.id
            ).first()
            
            if existing_link:
                return jsonify({
                    'success': False,
                    'message': 'This helper is already linked to this senior citizen'
                }), 400
            
            # Create new link
            new_link = HelperSeniorLink(
                helper_id=helper.id,
                senior_id=senior.id,
                senior_username=senior.username,
                senior_phone=senior.phone,
                relationship_type=relationship_type,
                responsibility_level=responsibility_level,
                status='pending'  # Requires senior confirmation
            )
            
            db.session.add(new_link)
            db.session.commit()
            
            # Create a helper request that senior needs to confirm
            helper_request = HelperRequest(
                senior_id=senior.id,
                helper_id=helper.id,
                request_type='invite_helper',
                status='pending'
            )
            db.session.add(helper_request)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': f'Linking request sent to {senior_username}. Awaiting confirmation.',
                'link': new_link.to_dict()
            }), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/seniors', methods=['GET'])
    @helper_login_required
    def get_helper_seniors():
        """Get list of seniors assigned to this helper"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            links = HelperSeniorLink.query.filter_by(
                helper_id=helper.id,
                status='active'
            ).all()
            
            seniors_list = []
            for link in links:
                senior = User.query.get(link.senior_id)
                if senior:
                    senior_data = senior.to_dict()
                    senior_data['link_info'] = link.to_dict()
                    seniors_list.append(senior_data)
            
            return jsonify({
                'success': True,
                'seniors': seniors_list,
                'count': len(seniors_list)
            }), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/pending-links', methods=['GET'])
    @helper_login_required
    def get_pending_links():
        """Get pending link requests for this helper"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            pending_links = HelperSeniorLink.query.filter_by(
                helper_id=helper.id,
                status='pending'
            ).all()
            
            return jsonify({
                'success': True,
                'pending_links': [link.to_dict() for link in pending_links],
                'count': len(pending_links)
            }), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/unlink-senior/<int:link_id>', methods=['DELETE'])
    @helper_login_required
    def unlink_senior(link_id):
        """Remove a senior from helper's list"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            link = HelperSeniorLink.query.get(link_id)
            if not link or link.helper_id != helper.id:
                return jsonify({'success': False, 'message': 'Link not found'}), 404
            
            link.status = 'inactive'
            link.deactivated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Senior unlinked successfully'
            }), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/update-permissions/<int:link_id>', methods=['PUT'])
    @helper_login_required
    def update_link_permissions(link_id):
        """Update permissions for a senior link"""
        try:
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            link = HelperSeniorLink.query.get(link_id)
            if not link or link.helper_id != helper.id:
                return jsonify({'success': False, 'message': 'Link not found'}), 404
            
            data = request.get_json()
            
            if 'can_access_location' in data:
                link.can_access_location = data['can_access_location']
            if 'can_access_health_data' in data:
                link.can_access_health_data = data['can_access_health_data']
            if 'can_access_medicine_schedule' in data:
                link.can_access_medicine_schedule = data['can_access_medicine_schedule']
            if 'can_receive_alerts' in data:
                link.can_receive_alerts = data['can_receive_alerts']
            if 'responsibility_level' in data:
                link.responsibility_level = data['responsibility_level']
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Permissions updated successfully',
                'link': link.to_dict()
            }), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    # ==================== HELPER ACTIVITY TRACKING ====================
    
    @app.route('/api/helper/activity-log', methods=['GET'])
    @helper_login_required
    def get_activity_log():
        """Get helper's activity log"""
        try:
            # HelperActivityLog imported via db
            
            helper = Helper.query.get(session['user_id'])
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            # Get last 50 activities
            logs = HelperActivityLog.query.filter_by(
                helper_id=helper.id
            ).order_by(HelperActivityLog.created_at.desc()).limit(50).all()
            
            return jsonify({
                'success': True,
                'logs': [log.to_dict() for log in logs]
            }), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/verify-senior', methods=['POST'])
    @helper_login_required
    def verify_senior():
        """Verify senior citizenship by asking security questions"""
        try:
            data = request.get_json()
            senior_username = data.get('senior_username')
            
            senior = User.query.filter_by(username=senior_username, role='senior').first()
            if not senior:
                return jsonify({'success': False, 'message': 'Senior not found'}), 404
            
            # Security questions (in real app, fetch from database)
            security_data = {
                'success': True,
                'questions': [
                    {'id': 1, 'question': 'What is your email address?', 'type': 'email'},
                    {'id': 2, 'question': 'What is your phone number?', 'type': 'phone'},
                    {'id': 3, 'question': 'What is your age?', 'type': 'number'}
                ]
            }
            
            return jsonify(security_data), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500
    
    
    @app.route('/api/helper/verify-answer', methods=['POST'])
    @helper_login_required
    def verify_answer():
        """Verify answer to security question"""
        try:
            helper = Helper.query.get(session['user_id'])
            data = request.get_json()
            
            senior_username = data.get('senior_username')
            question_id = data.get('question_id')
            answer = data.get('answer', '').strip()
            
            senior = User.query.filter_by(username=senior_username, role='senior').first()
            if not senior:
                return jsonify({'success': False, 'message': 'Senior not found'}), 404
            
            # Verify based on question
            verified = False
            if question_id == 1 and answer.lower() == senior.email.lower():
                verified = True
            elif question_id == 2 and answer == senior.phone:
                verified = True
            elif question_id == 3 and str(answer) == str(senior.age):
                verified = True
            
            if verified:
                # Update link status if exists
                link = HelperSeniorLink.query.filter_by(
                    helper_id=helper.id,
                    senior_id=senior.id
                ).first()
                
                if link:
                    link.status = 'active'
                    link.activated_at = datetime.utcnow()
                    db.session.commit()
            
            return jsonify({
                'success': verified,
                'message': 'Verified successfully' if verified else 'Answer is incorrect'
            }), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    # ==================== HOME LOCATION ROUTES ====================
    
    @app.route('/api/helper/set-home-location', methods=['POST'])
    @helper_login_required
    def set_home_location():
        """Set helper's home location"""
        try:
            data = request.json
            helper = Helper.query.get(session['user_id'])
            
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            if not profile:
                profile = HelperProfile(helper_id=helper.id)
                db.session.add(profile)
            
            profile.home_address = data.get('address')
            profile.home_city = data.get('city')
            profile.home_latitude = data.get('latitude')
            profile.home_longitude = data.get('longitude')
            
            db.session.commit()
            return jsonify({'success': True, 'message': 'Home location saved'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    # ==================== SAFE RADIUS ROUTES ====================
    
    @app.route('/api/helper/set-safe-radius', methods=['POST'])
    @helper_login_required
    def set_safe_radius():
        """Add safe radius zone for a senior"""
        try:
            data = request.json
            helper = Helper.query.get(session['user_id'])
            
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            # Check if helper has access to this senior
            link = HelperSeniorLink.query.filter_by(
                helper_id=helper.id,
                senior_id=data.get('senior_id')
            ).first()
            
            if not link:
                return jsonify({'success': False, 'message': 'You do not have access to this senior'}), 403
            
            # Store safe zone info in profile or separate table (for now, logging it)
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            if not profile:
                profile = HelperProfile(helper_id=helper.id)
                db.session.add(profile)
            
            # Add safe zone data
            if not hasattr(profile, 'safe_zones'):
                profile.safe_zones = '[]'
            
            import json
            try:
                zones = json.loads(profile.safe_zones or '[]')
            except:
                zones = []
            
            zones.append({
                'name': data.get('name'),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude'),
                'radius': data.get('radius'),
                'enable_alert': data.get('enable_alert'),
                'created_at': datetime.utcnow().isoformat()
            })
            
            profile.safe_zones = json.dumps(zones)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Safe zone added'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/helper/safe-zones', methods=['GET'])
    @helper_login_required
    def get_safe_zones():
        """Get all safe zones for helper"""
        try:
            helper = Helper.query.get(session['user_id'])
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            
            zones = []
            if profile and profile.safe_zones:
                try:
                    import json
                    zone_list = json.loads(profile.safe_zones)
                    for i, zone in enumerate(zone_list):
                        zone['id'] = i
                        # Get senior name
                        senior = User.query.get(zone.get('senior_id', 0))
                        zone['senior_name'] = senior.username if senior else 'Unknown'
                        zones.append(zone)
                except:
                    pass
            
            return jsonify({'success': True, 'zones': zones}), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/helper/delete-safe-zone/<int:zone_id>', methods=['DELETE'])
    @helper_login_required
    def delete_safe_zone(zone_id):
        """Delete a safe zone"""
        try:
            helper = Helper.query.get(session['user_id'])
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            
            if not profile or not profile.safe_zones:
                return jsonify({'success': False, 'message': 'Zone not found'}), 404
            
            import json
            zones = json.loads(profile.safe_zones)
            
            if zone_id < len(zones):
                zones.pop(zone_id)
                profile.safe_zones = json.dumps(zones)
                db.session.commit()
                return jsonify({'success': True, 'message': 'Zone deleted'}), 200
            
            return jsonify({'success': False, 'message': 'Zone not found'}), 404
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    # ==================== MEDICINE REMINDER ROUTES ====================
    
    @app.route('/api/helper/add-medicine-reminder', methods=['POST'])
    @helper_login_required
    def add_medicine_reminder():
        """Add medicine reminder for a senior"""
        try:
            data = request.json
            helper = Helper.query.get(session['user_id'])
            
            if not helper:
                return jsonify({'success': False, 'message': 'Helper not found'}), 404
            
            # Check if helper has access to this senior
            link = HelperSeniorLink.query.filter_by(
                helper_id=helper.id,
                senior_id=data.get('senior_id')
            ).first()
            
            if not link:
                return jsonify({'success': False, 'message': 'You do not have access to this senior'}), 403
            
            # Store medicine reminder
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            if not profile:
                profile = HelperProfile(helper_id=helper.id)
                db.session.add(profile)
            
            if not hasattr(profile, 'medicine_reminders'):
                profile.medicine_reminders = '[]'
            
            import json
            try:
                reminders = json.loads(profile.medicine_reminders or '[]')
            except:
                reminders = []
            
            reminders.append({
                'id': len(reminders),
                'senior_id': data.get('senior_id'),
                'medicine_name': data.get('medicine_name'),
                'dosage': data.get('dosage'),
                'frequency': data.get('frequency'),
                'time': data.get('time'),
                'notes': data.get('notes'),
                'created_at': datetime.utcnow().isoformat()
            })
            
            profile.medicine_reminders = json.dumps(reminders)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Medicine reminder added'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/helper/medicine-reminders', methods=['GET'])
    @helper_login_required
    def get_medicine_reminders():
        """Get all medicine reminders for helper"""
        try:
            helper = Helper.query.get(session['user_id'])
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            
            reminders = []
            if profile and profile.medicine_reminders:
                try:
                    import json
                    reminder_list = json.loads(profile.medicine_reminders)
                    for reminder in reminder_list:
                        # Get senior name
                        senior = User.query.get(reminder.get('senior_id'))
                        reminder['senior_name'] = senior.username if senior else 'Unknown'
                        reminders.append(reminder)
                except:
                    pass
            
            return jsonify({'success': True, 'reminders': reminders}), 200
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/helper/delete-medicine-reminder/<int:reminder_id>', methods=['DELETE'])
    @helper_login_required
    def delete_medicine_reminder(reminder_id):
        """Delete a medicine reminder"""
        try:
            helper = Helper.query.get(session['user_id'])
            profile = HelperProfile.query.filter_by(helper_id=helper.id).first()
            
            if not profile or not profile.medicine_reminders:
                return jsonify({'success': False, 'message': 'Reminder not found'}), 404
            
            import json
            reminders = json.loads(profile.medicine_reminders)
            
            reminders = [r for r in reminders if r.get('id') != reminder_id]
            profile.medicine_reminders = json.dumps(reminders)
            db.session.commit()
            
            return jsonify({'success': True, 'message': 'Reminder deleted'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500


import json
