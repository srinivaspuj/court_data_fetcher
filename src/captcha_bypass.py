import time
import random
import base64
import io
from typing import Optional, Dict, Any, Tuple
# Handle optional dependencies gracefully
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: PIL (Pillow) not available. Image processing features will be limited.")

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: pytesseract not available. OCR CAPTCHA bypass will be disabled.")

try:
    from playwright.sync_api import sync_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Error: Playwright not available. This is required for the application to work.")
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.logger import setup_logger
from config import Config

logger = setup_logger('captcha_bypass')

class CaptchaBypassManager:
    """
    Hybrid CAPTCHA bypass system with multiple strategies
    """
    
    def __init__(self):
        self.strategies = [
            self._strategy_session_reuse,
            self._strategy_stealth_headers,
            self._strategy_ocr_recognition,
            self._strategy_manual_fallback
        ]
        self.current_session = None
        self.session_cookies = None
        
    def bypass_captcha(self, page: Page, max_attempts: int = None) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Attempt to bypass CAPTCHA using multiple strategies
        
        Returns:
            (success: bool, method_used: str, metadata: dict)
        """
        if max_attempts is None:
            max_attempts = Config.MAX_CAPTCHA_ATTEMPTS
            
        for attempt in range(max_attempts):
            for strategy_idx, strategy in enumerate(self.strategies):
                strategy_name = strategy.__name__.replace('_strategy_', '')
                logger.info(f"Attempting CAPTCHA bypass - Strategy: {strategy_name}, Attempt: {attempt + 1}")
                
                try:
                    success, metadata = strategy(page)
                    if success:
                        logger.info(f"CAPTCHA bypass successful - Method: {strategy_name}")
                        return True, strategy_name, metadata
                    else:
                        logger.warning(f"CAPTCHA bypass failed - Method: {strategy_name}, Details: {metadata}")
                        
                except Exception as e:
                    logger.error(f"CAPTCHA strategy error - Method: {strategy_name}, Error: {str(e)}")
                    continue
                    
                # Add delay between attempts
                time.sleep(random.uniform(1, 3))
        
        logger.error("All CAPTCHA bypass strategies failed")
        return False, "all_failed", {"attempts": max_attempts}
    
    def _strategy_session_reuse(self, page: Page) -> Tuple[bool, Dict[str, Any]]:
        """
        Strategy 1: Reuse existing session cookies to bypass CAPTCHA
        """
        try:
            # Check if we have valid session cookies
            if self.session_cookies:
                # Set cookies from previous successful session
                for cookie in self.session_cookies:
                    page.context.add_cookies([cookie])
                
                # Try to navigate without CAPTCHA
                page.reload()
                time.sleep(2)
                
                # Check if CAPTCHA is still present
                captcha_present = page.locator('input[name="captcha"]').count() > 0
                if not captcha_present:
                    return True, {"method": "session_reuse", "cookies_used": len(self.session_cookies)}
            
            return False, {"method": "session_reuse", "reason": "no_valid_session"}
            
        except Exception as e:
            return False, {"method": "session_reuse", "error": str(e)}
    
    def _strategy_stealth_headers(self, page: Page) -> Tuple[bool, Dict[str, Any]]:
        """
        Strategy 2: Use stealth headers and user agent rotation
        """
        try:
            # Set random user agent
            user_agent = random.choice(Config.USER_AGENTS)
            page.set_extra_http_headers({
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0'
            })
            
            # Reload page with new headers
            page.reload()
            time.sleep(random.uniform(2, 4))
            
            # Check if CAPTCHA requirement changed
            captcha_present = page.locator('input[name="captcha"]').count() > 0
            if not captcha_present:
                return True, {"method": "stealth_headers", "user_agent": user_agent}
            
            # If CAPTCHA still present, try to proceed with OCR
            return False, {"method": "stealth_headers", "reason": "captcha_still_present"}
            
        except Exception as e:
            return False, {"method": "stealth_headers", "error": str(e)}
    
    def _strategy_ocr_recognition(self, page: Page) -> Tuple[bool, Dict[str, Any]]:
        """
        Strategy 3: OCR-based CAPTCHA recognition
        """
        # Check if required dependencies are available
        if not PIL_AVAILABLE or not TESSERACT_AVAILABLE:
            return False, {
                "method": "ocr",
                "reason": "dependencies_missing",
                "pil_available": PIL_AVAILABLE,
                "tesseract_available": TESSERACT_AVAILABLE
            }
        
        try:
            # Find CAPTCHA image
            captcha_img = page.locator('img[src*="captcha"], img[src*="Captcha"], img[alt*="captcha"]').first
            if captcha_img.count() == 0:
                return False, {"method": "ocr", "reason": "no_captcha_image_found"}
            
            # Screenshot the CAPTCHA
            captcha_screenshot = captcha_img.screenshot()
            
            # Process image for better OCR
            image = Image.open(io.BytesIO(captcha_screenshot))
            
            # Enhance image for OCR
            image = self._enhance_captcha_image(image)
            
            # Perform OCR
            captcha_text = pytesseract.image_to_string(
                image,
                config='--psm 8 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
            ).strip()
            
            if len(captcha_text) >= 3:  # Minimum expected CAPTCHA length
                # Fill CAPTCHA input
                captcha_input = page.locator('input[name="captcha"]')
                if captcha_input.count() > 0:
                    captcha_input.fill(captcha_text)
                    
                    # Calculate confidence score based on image quality
                    confidence = self._calculate_ocr_confidence(image, captcha_text)
                    
                    return True, {
                        "method": "ocr",
                        "captcha_text": captcha_text,
                        "confidence": confidence,
                        "image_size": image.size
                    }
            
            return False, {"method": "ocr", "reason": "low_confidence_text", "text": captcha_text}
            
        except Exception as e:
            return False, {"method": "ocr", "error": str(e)}
    
    def _strategy_manual_fallback(self, page: Page) -> Tuple[bool, Dict[str, Any]]:
        """
        Strategy 4: Manual CAPTCHA input fallback (for development/testing)
        """
        try:
            # This strategy would typically involve displaying CAPTCHA to user
            # For now, we'll return False to indicate manual intervention needed
            logger.warning("Manual CAPTCHA intervention required")
            
            # In a real implementation, this could:
            # 1. Save CAPTCHA image to temp file
            # 2. Display it in web interface
            # 3. Wait for user input
            # 4. Continue with user-provided CAPTCHA
            
            return False, {
                "method": "manual_fallback", 
                "reason": "manual_intervention_required",
                "action": "display_captcha_to_user"
            }
            
        except Exception as e:
            return False, {"method": "manual_fallback", "error": str(e)}
    
    def _enhance_captcha_image(self, image):
        """
        Enhance CAPTCHA image for better OCR recognition
        """
        if not PIL_AVAILABLE:
            return image
            
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Resize if too small
        if image.width < 100 or image.height < 30:
            image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)
        
        # Apply threshold to make text clearer
        threshold = 128
        image = image.point(lambda p: p > threshold and 255)
        
        return image
    
    def _calculate_ocr_confidence(self, image, text: str) -> float:
        """
        Calculate confidence score for OCR result
        """
        # Basic confidence calculation based on:
        # - Text length
        # - Image quality
        # - Character consistency
        
        confidence = 0.5  # Base confidence
        
        # Length factor
        if 4 <= len(text) <= 6:
            confidence += 0.2
        elif len(text) < 4:
            confidence -= 0.3
        
        # Character consistency (alphanumeric)
        if text.isalnum():
            confidence += 0.2
        
        # Image size factor (only if PIL is available)
        if PIL_AVAILABLE and hasattr(image, 'width') and hasattr(image, 'height'):
            if image.width >= 100 and image.height >= 30:
                confidence += 0.1
        
        return min(1.0, max(0.0, confidence))
    
    def save_session(self, page: Page):
        """
        Save current session cookies for reuse
        """
        try:
            self.session_cookies = page.context.cookies()
            logger.info(f"Saved {len(self.session_cookies)} session cookies")
        except Exception as e:
            logger.error(f"Failed to save session cookies: {e}")
    
    def clear_session(self):
        """
        Clear saved session data
        """
        self.session_cookies = None
        self.current_session = None
        logger.info("Cleared session data")