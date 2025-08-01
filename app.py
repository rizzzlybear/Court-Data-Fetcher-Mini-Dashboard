"""
Indian Court Case Tracker - Main Flask Application
"""

import os
import json
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from models import Query, Case, create_engine_and_session, init_database
from scraper import search_case
import asyncio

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

# Initialize database
try:
    engine, Session = create_engine_and_session()
    logger.info("Database connection established")
except Exception as e:
    logger.error(f"Database connection failed: {e}")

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

@app.route('/')
def index():
    """Main search page"""
    return render_template('index.html', case_types=CASE_TYPES)

@app.route('/search', methods=['POST'])
def search():
    """Handle case search"""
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
        session = Session()
        query = Query(
            case_type=case_type,
            case_number=case_number,
            filing_year=filing_year,
            status='pending'
        )
        session.add(query)
        session.commit()
        query_id = query.id
        session.close()
        
        logger.info(f"Search initiated: {case_type} {case_number}/{filing_year}")
        
        # Perform the search
        try:
            result = search_case(case_type, case_number, filing_year)
            
            # Update query status
            session = Session()
            query = session.query(Query).filter_by(id=query_id).first()
            if query:
                query.status = 'success' if 'error' not in result else 'error'
                query.response_data = result
                if 'error' in result:
                    query.error_message = result['error']
                session.commit()
            session.close()
            
            if 'error' in result:
                flash(f'Search failed: {result["error"]}', 'error')
                return redirect(url_for('index'))
            
            # Store case information
            session = Session()
            case = Case(
                case_type=case_type,
                case_number=case_number,
                filing_year=filing_year,
                petitioner=result.get('petitioner', ''),
                respondent=result.get('respondent', ''),
                filing_date=result.get('filing_date', ''),
                next_hearing_date=result.get('next_hearing_date', ''),
                orders=result.get('orders', [])
            )
            session.add(case)
            session.commit()
            case_id = case.id
            session.close()
            
            flash('Case found successfully!', 'success')
            return redirect(url_for('case_details', case_id=case_id))
            
        except Exception as e:
            logger.error(f"Search error: {e}")
            
            # Update query status
            session = Session()
            query = session.query(Query).filter_by(id=query_id).first()
            if query:
                query.status = 'error'
                query.error_message = str(e)
                session.commit()
            session.close()
            
            flash(f'An error occurred during search: {str(e)}', 'error')
            return redirect(url_for('index'))
            
    except Exception as e:
        logger.error(f"Unexpected error in search: {e}")
        flash('An unexpected error occurred', 'error')
        return redirect(url_for('index'))

@app.route('/case/<int:case_id>')
def case_details(case_id):
    """Display case details"""
    try:
        session = Session()
        case = session.query(Case).filter_by(id=case_id).first()
        session.close()
        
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
        
        # Perform search
        result = search_case(case_type, case_number, filing_year)
        
        # Log the search
        session = Session()
        query = Query(
            case_type=case_type,
            case_number=case_number,
            filing_year=filing_year,
            status='success' if 'error' not in result else 'error',
            response_data=result
        )
        session.add(query)
        session.commit()
        session.close()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"API search error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/queries')
def api_queries():
    """API endpoint to get search history"""
    try:
        session = Session()
        queries = session.query(Query).order_by(Query.search_timestamp.desc()).limit(50).all()
        session.close()
        
        return jsonify([{
            'id': q.id,
            'case_type': q.case_type,
            'case_number': q.case_number,
            'filing_year': q.filing_year,
            'status': q.status,
            'timestamp': q.search_timestamp.isoformat(),
            'error': q.error_message
        } for q in queries])
        
    except Exception as e:
        logger.error(f"API queries error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def search_history():
    """Display search history"""
    try:
        session = Session()
        queries = session.query(Query).order_by(Query.search_timestamp.desc()).limit(100).all()
        session.close()
        
        return render_template('history.html', queries=queries)
        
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
    
    # Initialize database if needed
    try:
        init_database()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    # Run the application
    debug = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=5000) 