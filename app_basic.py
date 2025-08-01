"""
Indian Court Case Tracker - Basic Flask Application
For initial testing without complex dependencies
"""

import os
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Case types for Delhi High Court
CASE_TYPES = [
    'Writ Petition (Civil)',
    'Writ Petition (Criminal)',
    'Civil Appeal',
    'Criminal Appeal',
    'Special Leave Petition',
    'Contempt Petition',
    'Arbitration Petition',
    'Company Petition',
    'Tax Reference',
    'Income Tax Appeal',
    'Sales Tax Reference',
    'Customs Appeal',
    'Excise Appeal',
    'Service Tax Appeal',
    'Central Excise Appeal',
    'Customs, Excise & Service Tax Appellate Tribunal Appeal',
    'Other'
]

# Simple in-memory storage for demo
search_history = []
case_data = {}

@app.route('/')
def index():
    """Main search page"""
    return render_template('index.html', case_types=CASE_TYPES)

@app.route('/search', methods=['POST'])
def search():
    """Handle case search - Basic version for testing"""
    try:
        case_type = request.form.get('case_type')
        case_number = request.form.get('case_number')
        filing_year = request.form.get('filing_year')
        
        # Validate inputs
        if not all([case_type, case_number, filing_year]):
            flash('All fields are required', 'error')
            return redirect(url_for('index'))
        
        if not filing_year.isdigit() or len(filing_year) != 4:
            flash('Please enter a valid 4-digit year', 'error')
            return redirect(url_for('index'))
        
        # Log the search query
        search_entry = {
            'id': len(search_history) + 1,
            'case_type': case_type,
            'case_number': case_number,
            'filing_year': filing_year,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }
        search_history.append(search_entry)
        
        logger.info(f"Search initiated: {case_type} {case_number}/{filing_year}")
        
        # Create a mock result
        mock_result = {
            'petitioner': f'Test Petitioner for {case_number}',
            'respondent': f'Test Respondent for {case_number}',
            'filing_date': f'{filing_year}-01-15',
            'next_hearing_date': f'{filing_year}-02-20',
            'orders': [
                {
                    'title': f'Order for Case {case_number}',
                    'url': '#'
                }
            ]
        }
        
        # Store case information
        case_id = len(case_data) + 1
        case_data[case_id] = {
            'id': case_id,
            'case_type': case_type,
            'case_number': case_number,
            'filing_year': filing_year,
            'petitioner': mock_result.get('petitioner', ''),
            'respondent': mock_result.get('respondent', ''),
            'filing_date': mock_result.get('filing_date', ''),
            'next_hearing_date': mock_result.get('next_hearing_date', ''),
            'orders': mock_result.get('orders', []),
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        flash('Case found successfully! (Demo Mode)', 'success')
        return redirect(url_for('case_details', case_id=case_id))
            
    except Exception as e:
        logger.error(f"Unexpected error in search: {e}")
        flash('An unexpected error occurred', 'error')
        return redirect(url_for('index'))

@app.route('/case/<int:case_id>')
def case_details(case_id):
    """Display case details"""
    try:
        case = case_data.get(case_id)
        
        if not case:
            flash('Case not found', 'error')
            return redirect(url_for('index'))
        
        return render_template('case_details.html', case=case)
        
    except Exception as e:
        logger.error(f"Error displaying case details: {e}")
        flash('Error loading case details', 'error')
        return redirect(url_for('index'))

@app.route('/download/<filename>')
def download_pdf(filename):
    """Download PDF file"""
    try:
        # Ensure filename is secure
        filename = secure_filename(filename)
        return send_from_directory('downloads', filename, as_attachment=True)
    except Exception as e:
        logger.error(f"Error downloading PDF: {e}")
        flash('Error downloading file', 'error')
        return redirect(url_for('index'))

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for case search"""
    try:
        data = request.get_json()
        case_type = data.get('case_type')
        case_number = data.get('case_number')
        filing_year = data.get('filing_year')
        
        if not all([case_type, case_number, filing_year]):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Mock result for testing
        result = {
            'petitioner': f'Test Petitioner for {case_number}',
            'respondent': f'Test Respondent for {case_number}',
            'filing_date': f'{filing_year}-01-15',
            'next_hearing_date': f'{filing_year}-02-20',
            'orders': [
                {
                    'title': f'Order for Case {case_number}',
                    'url': '#'
                }
            ]
        }
        
        # Log the search
        search_entry = {
            'id': len(search_history) + 1,
            'case_type': case_type,
            'case_number': case_number,
            'filing_year': filing_year,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        }
        search_history.append(search_entry)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"API search error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/queries')
def api_queries():
    """API endpoint to get search history"""
    try:
        return jsonify(search_history[-50:])  # Return last 50 searches
        
    except Exception as e:
        logger.error(f"API queries error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def search_history_page():
    """Display search history"""
    try:
        return render_template('history.html', queries=search_history[-100:])  # Last 100 searches
        
    except Exception as e:
        logger.error(f"Error loading search history: {e}")
        flash('Error loading search history', 'error')
        return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Ensure directories exist
    os.makedirs('downloads', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    logger.info("Starting Indian Court Case Tracker (Basic Mode)")
    logger.info("Database: In-memory storage (demo mode)")
    
    # Run the application
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=5001) 