#!/usr/bin/env python3
"""
Database initialization script for Indian Court Tracker
"""

import os
from models import init_database

def create_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        'downloads',
        'logs',
        'static',
        'templates'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")

def main():
    """Initialize the application"""
    print("Initializing Indian Court Tracker...")
    
    # Create directories
    create_directories()
    
    # Initialize database
    try:
        engine = init_database()
        print("✓ Database initialized successfully")
        print(f"✓ Database file: {engine.url}")
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        return False
    
    print("\n✓ Setup completed successfully!")
    print("\nNext steps:")
    print("1. Copy env.example to .env and configure your settings")
    print("2. Install Playwright browsers: playwright install")
    print("3. Run the application: python app.py")
    
    return True

if __name__ == "__main__":
    main() 