import os
import time
import json
from flask import Flask, Response, render_template, request, redirect, url_for, jsonify, send_file
import requests
from werkzeug.exceptions import HTTPException
from datetime import datetime
# from utils import fetch_case_data  # Not needed, using CourtCaseFetcher directly


# Import our enhanced modules
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import config
from src.db_config import init_db, QueryLog, CaptchaAttempt
from src.simple_fetcher import SimpleCaseFetcher
from src.logger import setup_logger

# Initialize logger
logger = setup_logger('flask_app')

def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__, template_folder='templates', static_folder='../static')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database
    init_db(app)
    
    # Initialize case fetcher (simplified version)
    case_fetcher = SimpleCaseFetcher()
    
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
                # Fetch case data using simplified fetcher
                case_details = case_fetcher.fetch_case_data(
                    case_type, case_number, filing_year, query_log.id
                )
                
                response_time = time.time() - start_time
                
                # Update query log with success
                query_log.set_success(case_details, response_time)
                
                if case_details:
                    logger.info(f"Successfully fetched case details")
                    return render_template('result.html', result=case_details)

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
    
    @app.route('/download-results-pdf')
    def download_results_pdf():
        """Download case search results as PDF"""
        case_type = request.args.get('type', 'Unknown')
        case_number = request.args.get('number', 'Unknown')
        filing_year = request.args.get('year', 'Unknown')
        
        try:
            # Get the case details again
            case_details = case_fetcher.fetch_case_data(case_type, case_number, filing_year)
            
            if not case_details:
                return jsonify({'error': 'Case details not found'}), 404
            
            # Generate PDF content as HTML
            pdf_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Case Details - {case_type}/{case_number}/{filing_year}</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .header {{ text-align: center; border-bottom: 2px solid #333; padding-bottom: 10px; }}
                    .case-info {{ margin: 20px 0; }}
                    .detail {{ margin: 10px 0; }}
                    .label {{ font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Delhi High Court</h1>
                    <h2>Case Details Report</h2>
                </div>
                <div class="case-info">
                    <div class="detail"><span class="label">Case Number:</span> {case_type}/{case_number}/{filing_year}</div>
                    <div class="detail"><span class="label">Parties:</span> {case_details.get('parties', 'N/A')}</div>
                    <div class="detail"><span class="label">Court:</span> {case_details.get('court', 'N/A')}</div>
                    <div class="detail"><span class="label">Status:</span> {case_details.get('status', 'N/A')}</div>
                    <div class="detail"><span class="label">Judge:</span> {case_details.get('judge', 'N/A')}</div>
                    <div class="detail"><span class="label">Next Hearing:</span> {case_details.get('next_hearing', 'N/A')}</div>
                    <div class="detail"><span class="label">Filing Date:</span> {case_details.get('filing_date', 'N/A')}</div>
                    <div class="detail"><span class="label">Last Order Date:</span> {case_details.get('last_order_date', 'N/A')}</div>
                </div>
                <div style="margin-top: 30px; font-size: 12px; color: #666;">
                    Generated on: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br>
                    Source: Court Data Fetcher Application
                </div>
            </body>
            </html>
            """
            
            filename = f"case_details_{case_type}_{case_number}_{filing_year}.html"
            
            return Response(
                pdf_html,
                mimetype='text/html',
                headers={
                    'Content-Disposition': f'attachment; filename="{filename}"'
                }
            )
            
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            return jsonify({'error': 'Failed to generate PDF'}), 500
    
    @app.route('/api/stats')
    def get_stats():
        """Get application statistics"""
        try:
            with app.app_context():
                total_queries = QueryLog.query.count()
                successful_queries = QueryLog.query.filter_by(status='success').count()
                failed_queries = QueryLog.query.filter_by(status='failed').count()
                
                from datetime import timedelta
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
        logger.error(f"HTTP Exception: {e.code} - {e.description}")
        return render_template('error.html',
                             message=f"Server error ({e.code}). Please try again later."), e.code
    
    @app.errorhandler(500)
    def handle_internal_error(e):
        logger.error(f"Internal server error: {e}")
        return render_template('error.html',
                             message="Internal server error. Please try again later."), 500
    
    @app.before_request
    def log_request():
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
