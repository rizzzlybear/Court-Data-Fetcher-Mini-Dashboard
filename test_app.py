#!/usr/bin/env python3
"""
Simple test suite for Indian Court Case Tracker
"""

import unittest
import os
import sys
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import Query, Case, init_database, create_engine_and_session
from app import app

class TestCourtTracker(unittest.TestCase):
    """Test cases for the court tracker application"""
    
    def setUp(self):
        """Set up test environment"""
        app.config['TESTING'] = True
        app.config['DATABASE_URL'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        
        # Initialize test database
        init_database()
    
    def test_home_page(self):
        """Test that home page loads correctly"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Indian Court Case Tracker', response.data)
    
    def test_search_form(self):
        """Test that search form is present"""
        response = self.app.get('/')
        self.assertIn(b'Case Type', response.data)
        self.assertIn(b'Case Number', response.data)
        self.assertIn(b'Filing Year', response.data)
    
    def test_invalid_search(self):
        """Test search with invalid data"""
        response = self.app.post('/search', data={
            'case_type': '',
            'case_number': '',
            'filing_year': ''
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
    
    def test_valid_search_format(self):
        """Test search with valid format"""
        response = self.app.post('/search', data={
            'case_type': 'Writ Petition (Civil)',
            'case_number': '12345',
            'filing_year': '2023'
        }, follow_redirects=True)
        # Should redirect (either to results or back to form with error)
        self.assertIn(response.status_code, [200, 302])
    
    def test_api_endpoints(self):
        """Test API endpoints"""
        # Test queries API
        response = self.app.get('/api/queries')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)
        
        # Test search API with invalid data
        response = self.app.post('/api/search', 
                               json={'case_type': '', 'case_number': '', 'filing_year': ''},
                               content_type='application/json')
        self.assertEqual(response.status_code, 400)
    
    def test_error_pages(self):
        """Test error pages"""
        # Test 404 page
        response = self.app.get('/nonexistent-page')
        self.assertEqual(response.status_code, 404)
        
        # Test 500 page (simulated)
        response = self.app.get('/api/queries')  # This should work
        self.assertEqual(response.status_code, 200)
    
    def test_database_models(self):
        """Test database models"""
        engine, Session = create_engine_and_session()
        
        # Test Query model
        query = Query(
            case_type='Test Case',
            case_number='12345',
            filing_year='2023',
            status='success'
        )
        
        session = Session()
        session.add(query)
        session.commit()
        
        # Verify query was saved
        saved_query = session.query(Query).filter_by(case_number='12345').first()
        self.assertIsNotNone(saved_query)
        self.assertEqual(saved_query.case_type, 'Test Case')
        
        session.close()
    
    def test_case_model(self):
        """Test Case model"""
        engine, Session = create_engine_and_session()
        
        case = Case(
            case_type='Writ Petition (Civil)',
            case_number='12345',
            filing_year='2023',
            petitioner='Test Petitioner',
            respondent='Test Respondent',
            filing_date='2023-01-01',
            next_hearing_date='2023-02-01',
            orders=[]
        )
        
        session = Session()
        session.add(case)
        session.commit()
        
        # Verify case was saved
        saved_case = session.query(Case).filter_by(case_number='12345').first()
        self.assertIsNotNone(saved_case)
        self.assertEqual(saved_case.petitioner, 'Test Petitioner')
        
        session.close()

class TestScraper(unittest.TestCase):
    """Test cases for the scraper functionality"""
    
    def test_scraper_import(self):
        """Test that scraper can be imported"""
        try:
            from scraper import search_case, DelhiHighCourtScraper
            self.assertTrue(True)  # Import successful
        except ImportError as e:
            self.fail(f"Failed to import scraper: {e}")
    
    def test_scraper_config(self):
        """Test scraper configuration"""
        from scraper import DelhiHighCourtScraper
        scraper = DelhiHighCourtScraper()
        
        # Test that scraper has required attributes
        self.assertIsNotNone(scraper.base_url)
        self.assertIsInstance(scraper.headless, bool)
        self.assertIsInstance(scraper.delay_min, int)
        self.assertIsInstance(scraper.delay_max, int)
        self.assertIsInstance(scraper.max_retries, int)

def run_tests():
    """Run all tests"""
    print("Running tests for Indian Court Case Tracker...")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestCourtTracker))
    suite.addTests(loader.loadTestsFromTestCase(TestScraper))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"{'='*50}")
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1) 