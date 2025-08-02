from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

def init_db(app):
    """Initialize database with app configuration"""
    db.init_app(app)
    with app.app_context():
        db.create_all()

class QueryLog(db.Model):
    """Enhanced query log model with comprehensive tracking"""
    __tablename__ = 'query_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Query parameters
    case_type = db.Column(db.String(50), nullable=False)
    case_number = db.Column(db.String(50), nullable=False)
    filing_year = db.Column(db.String(4), nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    completed_at = db.Column(db.DateTime)
    
    # Results and status
    status = db.Column(db.String(20), default='pending')  # pending, success, failed
    result_count = db.Column(db.Integer, default=0)
    raw_result = db.Column(db.Text)
    error_message = db.Column(db.Text)
    
    # Performance metrics
    response_time = db.Column(db.Float)  # in seconds
    captcha_method = db.Column(db.String(50))  # bypass method used
    captcha_attempts = db.Column(db.Integer, default=0)
    
    # Request metadata
    user_agent = db.Column(db.String(500))
    ip_address = db.Column(db.String(45))
    session_id = db.Column(db.String(100))
    
    def __init__(self, case_type, case_number, filing_year, **kwargs):
        self.case_type = case_type
        self.case_number = case_number
        self.filing_year = filing_year
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def save(self):
        """Save the log entry to database"""
        try:
            db.session.add(self)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error saving query log: {e}")
            return False
    
    def update_status(self, status, **kwargs):
        """Update log entry status and metrics"""
        self.status = status
        self.completed_at = datetime.utcnow()
        
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        return self.save()
    
    def set_success(self, results, response_time, captcha_method=None):
        """Mark query as successful with results"""
        result_count = len(results) if isinstance(results, list) else 1 if results else 0
        return self.update_status(
            'success',
            result_count=result_count,
            raw_result=json.dumps(results) if results else None,
            response_time=response_time,
            captcha_method=captcha_method
        )
    
    def set_failure(self, error_message, response_time=None, captcha_method=None):
        """Mark query as failed with error details"""
        return self.update_status(
            'failed',
            error_message=str(error_message),
            response_time=response_time,
            captcha_method=captcha_method
        )
    
    def to_dict(self):
        """Convert log entry to dictionary"""
        return {
            'id': self.id,
            'case_type': self.case_type,
            'case_number': self.case_number,
            'filing_year': self.filing_year,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'status': self.status,
            'result_count': self.result_count,
            'response_time': self.response_time,
            'captcha_method': self.captcha_method,
            'error_message': self.error_message
        }

class CaptchaAttempt(db.Model):
    """Track CAPTCHA bypass attempts for analysis"""
    __tablename__ = 'captcha_attempts'
    
    id = db.Column(db.Integer, primary_key=True)
    query_log_id = db.Column(db.Integer, db.ForeignKey('query_logs.id'))
    
    method = db.Column(db.String(50), nullable=False)  # session_reuse, ocr, manual, etc.
    success = db.Column(db.Boolean, default=False)
    attempt_time = db.Column(db.DateTime, default=datetime.utcnow)
    processing_time = db.Column(db.Float)  # time taken for this attempt
    
    # Method-specific data
    confidence_score = db.Column(db.Float)  # for OCR methods
    error_details = db.Column(db.Text)
    
    def save(self):
        """Save the captcha attempt to database"""
        try:
            db.session.add(self)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            print(f"Error saving captcha attempt: {e}")
            return False