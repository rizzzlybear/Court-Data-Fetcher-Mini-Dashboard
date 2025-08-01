#!/usr/bin/env python3
"""
Demonstration script for Indian Court Case Tracker
Shows the application working with sample data
"""

import requests
import json
import time

def test_home_page():
    """Test the home page"""
    print("🏠 Testing Home Page...")
    try:
        response = requests.get('http://localhost:5001')
        if response.status_code == 200:
            print("✅ Home page loaded successfully!")
            return True
        else:
            print(f"❌ Home page failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing home page: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🔌 Testing API Endpoints...")
    
    # Test queries API
    try:
        response = requests.get('http://localhost:5001/api/queries')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API queries endpoint working! Found {len(data)} queries")
        else:
            print(f"❌ API queries failed with status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing API queries: {e}")
    
    # Test search API
    try:
        search_data = {
            'case_type': 'Writ Petition (Civil)',
            'case_number': '12345',
            'filing_year': '2023'
        }
        response = requests.post('http://localhost:5001/api/search', 
                               json=search_data,
                               headers={'Content-Type': 'application/json'})
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API search endpoint working! Found petitioner: {data.get('petitioner', 'N/A')}")
        else:
            print(f"❌ API search failed with status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing API search: {e}")

def test_search_functionality():
    """Test the search functionality"""
    print("\n🔍 Testing Search Functionality...")
    
    # Test form submission
    try:
        form_data = {
            'case_type': 'Civil Appeal',
            'case_number': '67890',
            'filing_year': '2024'
        }
        response = requests.post('http://localhost:5001/search', data=form_data)
        if response.status_code in [200, 302]:  # 302 is redirect
            print("✅ Search form submission working!")
        else:
            print(f"❌ Search form failed with status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing search form: {e}")

def show_application_info():
    """Show application information"""
    print("\n" + "="*60)
    print("🏛️  INDIAN COURT CASE TRACKER - DEMO")
    print("="*60)
    print("✅ Application is running successfully!")
    print("🌐 Access the application at: http://localhost:5001")
    print("📊 Features available:")
    print("   • Case search form")
    print("   • Mock case results")
    print("   • Search history")
    print("   • API endpoints")
    print("   • Beautiful UI with Bootstrap")
    print("="*60)
    print("🎯 Next steps:")
    print("   1. Open http://localhost:5001 in your browser")
    print("   2. Try searching for a case")
    print("   3. View the search history")
    print("   4. Explore the API endpoints")
    print("="*60)

def main():
    """Main demonstration function"""
    print("🚀 Starting Indian Court Case Tracker Demo...")
    
    # Wait a moment for the server to start
    time.sleep(2)
    
    # Test the application
    home_success = test_home_page()
    
    if home_success:
        test_api_endpoints()
        test_search_functionality()
        show_application_info()
    else:
        print("❌ Application is not running properly. Please check the logs.")
        print("💡 Make sure the Flask app is running with: python app_basic.py")

if __name__ == "__main__":
    main() 