import os
import time
import json
from flask import Flask, Response, render_template, request, redirect, url_for, jsonify, send_file
import requests
from werkzeug.exceptions import HTTPException
from datetime import datetime

# Import our enhanced modules
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config
from src.db_config import init_db, QueryLog, CaptchaAttempt
from src.fetch_case_details import CourtCaseFetcher
from src.logger import setup_logger

# Initialize logger
logger = setup_logger('flask_app')

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database
    init_db(app)
    
    # Initialize case fetcher
    case_fetcher = CourtCaseFetcher()
    
    # Delhi High Court case types (real options)
    CASE_TYPES = {
        'WP(C)': 'Writ Petition (Civil)',
        'WP(CRL)': 'Writ Petition (Criminal)',
        'CS(OS)': 'Civil Suit (Original Side)',
        'CS(COMM)': 'Commercial Suit',
        'CRL.A.': 'Criminal Appeal',
        'CRL.REV.': 'Criminal Revision',
        'FAO': 'First Appeal from Order',
        'RFA': 'Regular First Appeal',
        'CM': 'Civil Miscellaneous',
        'CRL.M.C.': 'Criminal Miscellaneous Case',
        'ARB.P.': 'Arbitration Petition',
        'CONT.CAS': 'Contempt Case',
        'PIL': 'Public Interest Litigation'
    }
    
    @app.route('/')
    def index():
        """Main page with case search form"""
        logger.info("Rendering main page")
        return render_template('index.html', case_types=CASE_TYPES)
    
    @app.route('/api/case-types')
    def get_case_types():
        """API endpoint to get available case types"""
        return jsonify(CASE_TYPES)
    
    @app.route('/fetch', methods=['POST'])
    def fetch_case_details():
        """Fetch case details from Delhi High Court"""
        start_time = time.time()
        
        try:
            # Get form data
            case_type = request.form.get('case_type', '').strip()
            case_number = request.form.get('case_number', '').strip()
            filing_year = request.form.get('filing_year', '').strip()
            
            # Validate input
            if not all([case_type, case_number, filing_year]):
                return render_template('error.html',
                                     message="Please fill in all required fields: Case Type, Case Number, and Filing Year.")
            
            # Validate case type
            if case_type not in CASE_TYPES:
                return render_template('error.html',
                                     message=f"Invalid case type. Please select from available options.")
            
            # Validate year
            try:
                year_int = int(filing_year)
                current_year = datetime.now().year
                if year_int < 1950 or year_int > current_year:
                    return render_template('error.html',
                                         message=f"Please enter a valid year between 1950 and {current_year}.")
            except ValueError:
                return render_template('error.html',
                                     message="Please enter a valid year.")
            
            logger.info(f"Processing case request: {case_type}/{case_number}/{filing_year}")
            
            # Create query log entry
            query_log = QueryLog(
                case_type=case_type,
                case_number=case_number,
                filing_year=filing_year,
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent', '')[:500]
            )
            query_log.save()
            
            try:
                # Fetch case data
                case_details = case_fetcher.fetch_case_data(
                    case_type, case_number, filing_year, query_log.id
                )
                
                response_time = time.time() - start_time
                
                # Update query log with success
                query_log.set_success(case_details, response_time)
                
                if case_details:
                    logger.info(f"Successfully fetched {len(case_details)} case entries")
                    return render_template('result.html',
                                         case_details=case_details,
                                         search_params={
                                             'case_type': case_type,
                                             'case_number': case_number,
                                             'filing_year': filing_year
                                         })
                else:
                    return render_template('error.html',
                                         message="No case found with the provided details. Please verify the case type, number, and year.")
            
            except Exception as scraping_error:
                response_time = time.time() - start_time
                error_message = str(scraping_error)
                
                # Update query log with failure
                query_log.set_failure(error_message, response_time)
                
                logger.error(f"Scraping failed: {error_message}")
                
                # Provide user-friendly error messages
                if "timeout" in error_message.lower():
                    user_message = "The court website is taking too long to respond. Please try again later."
                elif "captcha" in error_message.lower():
                    user_message = "Unable to bypass security verification. Please try again in a few minutes."
                elif "not found" in error_message.lower():
                    user_message = "Case not found. Please verify the case details and try again."
                else:
                    user_message = "Unable to fetch case details at the moment. Please try again later."
                
                return render_template('error.html', message=user_message)
        
        except Exception as e:
            logger.error(f"Unexpected error in fetch_case_details: {e}")
            return render_template('error.html',
                                 message="An unexpected error occurred. Please try again later.")
    
    @app.route('/download-pdf')
    def download_pdf():
        """Proxy PDF downloads from court website"""
        pdf_url = request.args.get('url')
        
        if not pdf_url:
            return jsonify({'error': 'PDF URL is required'}), 400
        
        try:
            logger.info(f"Proxying PDF download: {pdf_url}")
            
            # Validate URL is from Delhi High Court
            if not pdf_url.startswith('https://delhihighcourt.nic.in'):
                return jsonify({'error': 'Invalid PDF URL'}), 400
            
            # Fetch PDF with proper headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Referer': 'https://delhihighcourt.nic.in/',
                'Accept': 'application/pdf,application/octet-stream,*/*'
            }
            
            response = requests.get(pdf_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Create response with PDF content
            return Response(
                response.content,
                mimetype='application/pdf',
                headers={
                    'Content-Disposition': f'attachment; filename="court_order_{int(time.time())}.pdf"',
                    'Content-Length': str(len(response.content))
                }
            )
        
        except requests.RequestException as e:
            logger.error(f"PDF download failed: {e}")
            return jsonify({'error': 'Failed to download PDF'}), 500
        except Exception as e:
            logger.error(f"Unexpected error in PDF download: {e}")
            return jsonify({'error': 'An error occurred while downloading the PDF'}), 500
    
    @app.route('/api/stats')
    def get_stats():
        """Get application statistics"""
        try:
            with app.app_context():
                total_queries = QueryLog.query.count()
                successful_queries = QueryLog.query.filter_by(status='success').count()
                failed_queries = QueryLog.query.filter_by(status='failed').count()
                
                # Recent queries (last 24 hours)
                from datetime import datetime, timedelta
                yesterday = datetime.utcnow() - timedelta(days=1)
                recent_queries = QueryLog.query.filter(QueryLog.created_at >= yesterday).count()
                
                return jsonify({
                    'total_queries': total_queries,
                    'successful_queries': successful_queries,
                    'failed_queries': failed_queries,
                    'success_rate': round((successful_queries / total_queries * 100) if total_queries > 0 else 0, 2),
                    'recent_queries_24h': recent_queries
                })
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return jsonify({'error': 'Unable to fetch statistics'}), 500
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        """Handle HTTP exceptions"""
        logger.error(f"HTTP Exception: {e.code} - {e.description}")
        return render_template('error.html',
                             message=f"Server error ({e.code}). Please try again later."), e.code
    
    @app.errorhandler(500)
    def handle_internal_error(e):
        """Handle internal server errors"""
        logger.error(f"Internal server error: {e}")
        return render_template('error.html',
                             message="Internal server error. Please try again later."), 500
    
    @app.before_request
    def log_request():
        """Log incoming requests"""
        if request.endpoint not in ['static']:
            logger.debug(f"Request: {request.method} {request.path} from {request.remote_addr}")
    
    return app

# Create app instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info(f"Starting Court Data Fetcher on port {port} (debug={debug})")
    app.run(host='0.0.0.0', port=port, debug=debug)
