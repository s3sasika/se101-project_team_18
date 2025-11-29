#!/usr/bin/env python3
"""
Entry point to run the Fix My Life (FML) Flask application.
Uses the MySQL backend with the schema from build/schema.sql
"""

import sys
import os

# Add src to path so we can import the backend
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from backend.app import create_app

# Database credentials
DB_USERNAME = "s3sasika"
DB_PASSWORD = "password"

def main():
    print(f"\nConnecting to database as '{DB_USERNAME}'...")
    app = create_app(username=DB_USERNAME, password=DB_PASSWORD)
    
    print("\n🚀 Starting Fix My Life (FML) app...")
    print("   Visit: http://127.0.0.1:5000")
    print("   Press Ctrl+C to stop\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)

if __name__ == "__main__":
    main()
