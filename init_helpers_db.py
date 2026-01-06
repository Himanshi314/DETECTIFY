#!/usr/bin/env python3
"""
Initialize Helpers Database
Run this script once to set up the helpers database with proper schema
"""

import os
import sys
from flask import Flask

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def init_helpers_db():
    """Initialize the helpers database"""
    
    from app_auth import app, db, helpers_db
    from helpers_db import Helper, HelperProfile, HelperSeniorLink, HelperActivityLog, HelperRequest
    
    print("=" * 70)
    print("DETECTIFY - Helpers Database Initialization")
    print("=" * 70)
    
    with app.app_context():
        try:
            # Create all tables
            print("\n📦 Creating database tables...")
            db.create_all()
            helpers_db.create_all()
            print("✓ Main database tables created")
            print("✓ Helpers database tables created")
            
            # Verify tables exist
            print("\n🔍 Verifying database structure...")
            from sqlalchemy import inspect
            
            # Check main DB
            inspector = inspect(db.engine)
            main_tables = inspector.get_table_names()
            print(f"\n📋 Main Database Tables ({len(main_tables)}):")
            for table in sorted(main_tables):
                print(f"   • {table}")
            
            # Check helpers DB - need to access the engine from helpers_db
            try:
                helpers_engine = helpers_db.engine
                helpers_inspector = inspect(helpers_engine)
                helpers_tables = helpers_inspector.get_table_names()
                print(f"\n📋 Helpers Database Tables ({len(helpers_tables)}):")
                for table in sorted(helpers_tables):
                    print(f"   • {table}")
            except:
                print("\n⚠️  Could not verify helpers database tables")
            
            print("\n" + "=" * 70)
            print("✅ Database initialization completed successfully!")
            print("=" * 70)
            print("\n📝 Next Steps:")
            print("   1. Run the application: python run_app.py")
            print("   2. Navigate to http://localhost:5000/helper-login")
            print("   3. Create helper account or login with existing credentials")
            print("   4. Click 'Link New Senior' to connect with a senior citizen")
            print("\n" + "=" * 70)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error initializing database: {e}")
            import traceback
            traceback.print_exc()
            return False


if __name__ == '__main__':
    success = init_helpers_db()
    sys.exit(0 if success else 1)
