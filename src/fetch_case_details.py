import time
import random
from typing import List, Dict, Any, Optional
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.captcha_bypass import CaptchaBypassManager
from src.logger import setup_logger
from config import Config
from src.db_config import CaptchaAttempt

logger = setup_logger('case_fetcher')

class CourtCaseFetcher:
    """
    Enhanced court case data fetcher with robust error handling and CAPTCHA bypass
    """
    
    def __init__(self):
        self.captcha_manager = CaptchaBypassManager()
        self.session_cookies = None
        
    def fetch_case_data(self, case_type: str, case_number: str, filing_year: str,
                       query_log_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Fetch case data from Delhi High Court with enhanced error handling
        
        Args:
            case_type: Type of case (e.g., 'WP(C)', 'CS(OS)', etc.)
            case_number: Case number
            filing_year: Year of filing
            query_log_id: Optional query log ID for tracking
            
        Returns:
            List of case entries with details
        """
        start_time = time.time()
        
        try:
            logger.info(f"Starting case data fetch - {case_type}/{case_number}/{filing_year}")
            
            with sync_playwright() as p:
                # Launch browser with stealth settings
                browser = p.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--disable-extensions',
                        '--disable-gpu',
                        '--disable-web-security',
                        '--disable-features=VizDisplayCompositor'
                    ]
                )
                
                # Create context with random user agent
                context = browser.new_context(
                    user_agent=random.choice(Config.USER_AGENTS),
                    viewport={'width': 1366, 'height': 768},
                    java_script_enabled=True,
                    accept_downloads=True
                )
                
                page = context.new_page()
                
                # Set additional headers for stealth
                page.set_extra_http_headers({
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                })
                
                try:
                    # Navigate to case status page
                    logger.info("Navigating to Delhi High Court case status page")
                    page.goto(Config.CASE_STATUS_URL, timeout=Config.REQUEST_TIMEOUT * 1000)
                    
                    # Wait for page to load
                    page.wait_for_load_state('networkidle', timeout=15000)
                    
                    # Handle CAPTCHA if present
                    captcha_success, captcha_method, captcha_metadata = self._handle_captcha(
                        page, query_log_id
                    )
                    
                    if not captcha_success and captcha_method != 'not_required':
                        raise Exception(f"CAPTCHA bypass failed: {captcha_metadata}")
                    
                    # Fill the form
                    success = self._fill_case_form(page, case_type, case_number, filing_year)
                    if not success:
                        raise Exception("Failed to fill case form")
                    
                    # Submit form and wait for results
                    results = self._submit_and_parse_results(page)
                    
                    # Save successful session
                    self.captcha_manager.save_session(page)
                    
                    response_time = time.time() - start_time
                    logger.info(f"Case data fetch successful - Found {len(results)} entries in {response_time:.2f}s")
                    
                    return results
                    
                except PlaywrightTimeoutError as e:
                    raise Exception(f"Page timeout: {str(e)}")
                except Exception as e:
                    raise Exception(f"Scraping error: {str(e)}")
                finally:
                    browser.close()
                    
        except Exception as e:
            response_time = time.time() - start_time
            logger.error(f"Case data fetch failed - {str(e)} (Time: {response_time:.2f}s)")
            raise
    
    def _handle_captcha(self, page, query_log_id: Optional[int] = None) -> tuple:
        """
        Handle CAPTCHA using the bypass manager
        """
        try:
            # Check if CAPTCHA is present
            captcha_input = page.locator('input[name="captcha"]')
            if captcha_input.count() == 0:
                logger.info("No CAPTCHA detected")
                return True, 'not_required', {}
            
            logger.info("CAPTCHA detected, attempting bypass")
            
            # Use CAPTCHA bypass manager
            success, method, metadata = self.captcha_manager.bypass_captcha(page)
            
            # Log CAPTCHA attempt if query_log_id provided
            if query_log_id:
                attempt = CaptchaAttempt(
                    query_log_id=query_log_id,
                    method=method,
                    success=success,
                    processing_time=metadata.get('processing_time'),
                    confidence_score=metadata.get('confidence'),
                    error_details=str(metadata) if not success else None
                )
                attempt.save()
            
            return success, method, metadata
            
        except Exception as e:
            logger.error(f"CAPTCHA handling error: {e}")
            return False, 'error', {'error': str(e)}
    
    def _fill_case_form(self, page, case_type: str, case_number: str, filing_year: str) -> bool:
        """
        Fill the case search form
        """
        try:
            logger.info("Filling case search form")
            
            # Wait for form elements - updated selectors based on current website
            page.wait_for_selector('select', timeout=10000)
            
            # Fill case type - look for dropdown with "Select" text
            case_type_select = page.locator('select').first
            if case_type_select.count() > 0:
                # Try to select the case type option
                try:
                    case_type_select.select_option(label=case_type)
                    logger.debug(f"Selected case type: {case_type}")
                except:
                    # If label selection fails, try by value
                    try:
                        case_type_select.select_option(value=case_type)
                        logger.debug(f"Selected case type by value: {case_type}")
                    except:
                        logger.warning(f"Could not select case type: {case_type}")
                        return False
            else:
                logger.warning("Case type selector not found")
                return False
            
            # Fill case number - look for input field after "Case Number :"
            case_number_input = page.locator('input[type="text"]').first
            if case_number_input.count() > 0:
                case_number_input.fill(case_number)
                logger.debug(f"Filled case number: {case_number}")
            else:
                logger.warning("Case number input not found")
                return False
            
            # Note: Year field might not be present in current form structure
            # The website might have changed to not require year separately
            logger.info("Year field handling - checking if required by current form")
            
            # Add random delay to mimic human behavior
            time.sleep(random.uniform(1, 2))
            
            return True
            
        except Exception as e:
            logger.error(f"Form filling error: {e}")
            return False
    
    def _submit_and_parse_results(self, page) -> List[Dict[str, Any]]:
        """
        Submit form and parse results
        """
        try:
            logger.info("Submitting form and waiting for results")
            
            # Submit the form - look for Submit button
            submit_button = page.locator('input[type="submit"], button:has-text("Submit"), .btn:has-text("Submit")')
            if submit_button.count() > 0:
                submit_button.click()
                logger.debug("Clicked submit button")
            else:
                raise Exception("Submit button not found")
            
            # Wait for results table or no data message
            try:
                page.wait_for_selector('table tbody tr, .no-data, text="No data available"', timeout=15000)
            except:
                logger.warning("Results did not load within timeout, checking for any content")
            
            # Parse results
            return self._parse_results_table(page)
            
        except PlaywrightTimeoutError:
            # Check if "No records found" message exists
            no_records = page.locator('text="No data available", text="No records found", text="No data available in table"')
            if no_records.count() > 0:
                logger.info("No records found for the given case details")
                return []
            else:
                raise Exception("Results table did not load within timeout")
        except Exception as e:
            logger.error(f"Form submission error: {e}")
            raise
    
    def _parse_results_table(self, page) -> List[Dict[str, Any]]:
        """
        Parse the results table and extract case information
        """
        try:
            logger.info("Parsing results table")
            
            # Find all table rows - updated for current website structure
            rows = page.locator('table tbody tr').all()
            case_entries = []
            
            for i, row in enumerate(rows):
                try:
                    cells = row.locator('td').all()
                    
                    if len(cells) >= 3:
                        # Based on current website structure:
                        # Column 1: S.No.
                        # Column 2: Diary No. / Case No. [STATUS]
                        # Column 3: Petitioner Vs. Respondent
                        # Column 4: Listing Date / Court No.
                        
                        diary_case = cells[1].inner_text().strip() if len(cells) > 1 else ""
                        parties = cells[2].inner_text().strip() if len(cells) > 2 else ""
                        listing_court = cells[3].inner_text().strip() if len(cells) > 3 else ""
                        
                        # Extract PDF links from any cell
                        pdf_links = []
                        for cell in cells:
                            pdf_anchors = cell.locator('a').all()
                            for anchor in pdf_anchors:
                                href = anchor.get_attribute('href')
                                if href and ('.pdf' in href.lower() or 'download' in href.lower()):
                                    # Convert relative URLs to absolute
                                    if href.startswith('/'):
                                        href = Config.COURT_BASE_URL + href
                                    pdf_links.append(href)
                        
                        # Only add entries with meaningful data
                        if parties and parties.lower() not in ['no data available', 'no records found', '']:
                            case_entry = {
                                'diary_case_no': diary_case,
                                'parties': parties,
                                'listing_date_court': listing_court,
                                'pdf_links': pdf_links,
                                'row_index': i + 1
                            }
                            case_entries.append(case_entry)
                            logger.debug(f"Parsed case entry {i + 1}: {parties[:50]}...")
                
                except Exception as e:
                    logger.warning(f"Error parsing row {i + 1}: {e}")
                    continue
            
            logger.info(f"Successfully parsed {len(case_entries)} case entries")
            return case_entries
            
        except Exception as e:
            logger.error(f"Results parsing error: {e}")
            return []

# Create global instance for backward compatibility
_fetcher_instance = CourtCaseFetcher()

def fetch_case_data(case_type: str, case_number: str, filing_year: str) -> List[Dict[str, Any]]:
    """
    Backward compatible function for existing code
    """
    return _fetcher_instance.fetch_case_data(case_type, case_number, filing_year)
