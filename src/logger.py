import logging
import colorlog
import os
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

def setup_logger(name='court_fetcher', log_level=None):
    """
    Set up a comprehensive logging system with both file and console output
    """
    if log_level is None:
        log_level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    console_formatter = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    
    # Create file handler
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, f"{datetime.now().strftime('%Y-%m-%d')}_{Config.LOG_FILE}")
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

def log_scraping_attempt(logger, case_type, case_number, filing_year, method='unknown'):
    """Log a scraping attempt with details"""
    logger.info(f"Starting scraping attempt - Case: {case_type}/{case_number}/{filing_year}, Method: {method}")

def log_scraping_success(logger, case_type, case_number, filing_year, results_count, response_time):
    """Log successful scraping"""
    logger.info(f"Scraping successful - Case: {case_type}/{case_number}/{filing_year}, "
               f"Results: {results_count}, Time: {response_time:.2f}s")

def log_scraping_failure(logger, case_type, case_number, filing_year, error, method='unknown'):
    """Log failed scraping attempt"""
    logger.error(f"Scraping failed - Case: {case_type}/{case_number}/{filing_year}, "
                f"Method: {method}, Error: {str(error)}")

def log_captcha_attempt(logger, method, success=None):
    """Log CAPTCHA bypass attempt"""
    status = "SUCCESS" if success else "FAILED" if success is False else "ATTEMPTING"
    logger.info(f"CAPTCHA {status} - Method: {method}")

# Create default logger instance
default_logger = setup_logger()