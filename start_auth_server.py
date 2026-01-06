#!/usr/bin/env python3
"""
DETECTIFY - Start Server with Authentication
"""

from app_auth import app, db
import os
import webbrowser
from threading import Timer

def open_browser():
    """Open browser after server starts"""
    webbrowser.open('http://localhost:5000')

if __name__ == '__main__':
    # Initialize database
    with app.app_context():
        db.create_all()
        print("✓ Database initialized")
    
    print("\n" + "=" * 70)
    print("DETECTIFY - AI Object Detection with User Authentication")
    print("=" * 70)
    print("\n📍 Server starting on http://localhost:5000")
    print("\n🔐 Features:")
    print("   ✓ User Registration & Login")
    print("   ✓ Remember Me (30 days)")
    print("   ✓ Medicine Detection")
    print("   ✓ Currency Detection")
    print("   ✓ Object Detection (YOLO)")
    print("   ✓ Scan History & Analytics")
    print("\n🎯 First Time? Create a new account!")
    print("\n⏹️  Press Ctrl+C to stop the server")
    print("=" * 70 + "\n")
    
    # Open browser after 2 seconds
    timer = Timer(2.0, open_browser)
    timer.daemon = True
    timer.start()
    
    # Start server
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
