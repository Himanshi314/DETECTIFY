#!/usr/bin/env python3
"""
DETECTIFY - Application Launcher
Starts the Flask application with proper error handling
"""

import sys
import os

# Change to app directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

try:
    print("=" * 70)
    print("DETECTIFY - AI Object Detection App")
    print("=" * 70)
    print("Loading application...")
    
    from app_auth import app
    
    print("✓ Application loaded successfully")
    print("=" * 70)
    print("Starting server...")
    print("=" * 70)
    print("\n🌐 Web Interface: http://127.0.0.1:5000")
    print("📱 Mobile Access: http://192.168.x.x:5000")
    print("\nPress CTRL+C to stop the server")
    print("=" * 70 + "\n")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=True
    )

except KeyboardInterrupt:
    print("\n\n✓ Server stopped by user")
    sys.exit(0)
    
except Exception as e:
    print(f"\n❌ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
