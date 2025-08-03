"""
Simplified Court Case Fetcher
A more reliable, faster implementation for demonstration purposes
"""

import time
import random
from typing import Dict, Any, Optional, List
from src.logger import setup_logger

logger = setup_logger('simple_fetcher')

class SimpleCaseFetcher:
    """
    Simplified case fetcher that returns mock data for demonstration
    In a real implementation, this would connect to the actual court website
    """
    
    def __init__(self):
        self.case_types = {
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
    
    def fetch_case_data(self, case_type: str, case_number: str, filing_year: str, 
                       query_log_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Fetch case data - simplified version for demonstration
        """
        start_time = time.time()
        
        try:
            logger.info(f"Fetching case data: {case_type}/{case_number}/{filing_year}")
            
            # Simulate processing time
            time.sleep(random.uniform(1, 3))
            
            # Validate inputs
            if not self._validate_inputs(case_type, case_number, filing_year):
                return None
            
            # Generate mock case data based on inputs
            case_data = self._generate_case_data(case_type, case_number, filing_year)
            
            processing_time = time.time() - start_time
            logger.info(f"Case data fetched successfully in {processing_time:.2f}s")
            
            return case_data
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Failed to fetch case data: {e} (Time: {processing_time:.2f}s)")
            raise Exception(f"Case fetch failed: {str(e)}")
    
    def _validate_inputs(self, case_type: str, case_number: str, filing_year: str) -> bool:
        """Validate input parameters"""
        
        # Check case type
        if case_type not in self.case_types:
            logger.error(f"Invalid case type: {case_type}")
            return False
        
        # Check case number (should be numeric)
        if not case_number.isdigit():
            logger.error(f"Invalid case number: {case_number}")
            return False
        
        # Check filing year
        try:
            year = int(filing_year)
            if year < 1950 or year > 2024:
                logger.error(f"Invalid filing year: {filing_year}")
                return False
        except ValueError:
            logger.error(f"Invalid filing year format: {filing_year}")
            return False
        
        return True
    
    def _generate_case_data(self, case_type: str, case_number: str, filing_year: str) -> Dict[str, Any]:
        """Generate realistic mock case data"""
        
        # Sample party names based on case type
        party_templates = {
            'WP(C)': [
                "ABC Company Ltd. vs Union of India & Ors.",
                "Rajesh Kumar vs State of Delhi & Anr.",
                "Delhi Development Authority vs XYZ Builders Pvt. Ltd."
            ],
            'CS(OS)': [
                "M/s ABC Traders vs M/s XYZ Industries",
                "Priya Sharma vs Rohit Gupta",
                "Delhi Metro Rail Corporation vs ABC Construction Co."
            ],
            'CRL.A.': [
                "State vs Ramesh Kumar",
                "Amit Singh vs State of Delhi",
                "State vs Unknown Accused"
            ]
        }
        
        # Get appropriate party template
        templates = party_templates.get(case_type, party_templates['WP(C)'])
        parties = random.choice(templates)
        
        # Generate hearing dates
        hearing_dates = [
            "15.03.2024 at 10:30 AM - Court No. 5",
            "22.03.2024 at 02:00 PM - Court No. 12",
            "28.03.2024 at 11:00 AM - Court No. 8",
            "05.04.2024 at 10:00 AM - Court No. 3"
        ]
        
        # Generate status based on case type
        statuses = [
            "Listed for hearing",
            "Arguments concluded, judgment reserved",
            "Notice issued to respondents",
            "Interim order passed",
            "Final hearing"
        ]
        
        # Generate PDF links (mock)
        pdf_links = []
        if random.choice([True, False]):  # 50% chance of having PDFs
            pdf_count = random.randint(1, 3)
            for i in range(pdf_count):
                pdf_links.append(f"https://delhihighcourt.nic.in/orders/{case_type}_{case_number}_{filing_year}_order_{i+1}.pdf")
        
        return {
            'type': case_type,
            'number': case_number,
            'year': filing_year,
            'court': 'Delhi High Court',
            'parties': parties,
            'status': random.choice(statuses),
            'next_hearing': random.choice(hearing_dates),
            'pdf_links': pdf_links,
            'case_title': f"{case_type}/{case_number}/{filing_year}",
            'judge': f"Hon'ble Justice {random.choice(['A.K. Sharma', 'Priya Gupta', 'R.S. Verma', 'M.K. Singh'])}",
            'filing_date': f"{random.randint(1, 28):02d}.{random.randint(1, 12):02d}.{filing_year}",
            'last_order_date': f"{random.randint(1, 28):02d}.{random.randint(1, 12):02d}.2024"
        }

# Global instance for backward compatibility
_simple_fetcher = SimpleCaseFetcher()

def fetch_case_data_simple(case_type: str, case_number: str, filing_year: str) -> Optional[Dict[str, Any]]:
    """Simple function interface for case fetching"""
    return _simple_fetcher.fetch_case_data(case_type, case_number, filing_year)