#!/usr/bin/env python3
"""
Court Data Fetcher Startup Script
"""

import sys
import os
import subprocess
import time

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask',
        'flask-sqlalchemy',
        'playwright',
        'requests',
        'beautifulsoup4',
        'pytesseract',
        'pillow',
        'colorlog'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️ Missing packages: {', '.join(missing_packages)}")
        print("Please install them using:")
        print("pip install -r requirements.txt")
        return False
    
    return True

def check_playwright():
    """Check if Playwright browsers are installed"""
    print("\n🌐 Checking Playwright browsers...")
    
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("✅ Playwright Chromium browser available")
                return True
            except Exception as e:
                print(f"❌ Playwright browser not available: {e}")
                print("Please install browsers using:")
                print("playwright install chromium")
                return False
    except ImportError:
        print("❌ Playwright not installed")
        return False

def check_tesseract():
    """Check if Tesseract OCR is available"""
    print("\n👁️ Checking Tesseract OCR...")
    
    try:
        import pytesseract
        try:
            from PIL import Image
            pil_available = True
        except ImportError:
            print("⚠️ PIL (Pillow) not available")
            pil_available = False
        
        if pil_available:
            # Try to get Tesseract version
            version = pytesseract.get_tesseract_version()
            print(f"✅ Tesseract OCR v{version} available")
            return True
        else:
            print("⚠️ PIL required for Tesseract functionality")
            return False
    except ImportError:
        print("⚠️ pytesseract not available")
        print("CAPTCHA OCR features will be limited")
        print("Install Tesseract OCR for full functionality")
        return False
    except Exception as e:
        print(f"⚠️ Tesseract OCR not available: {e}")
        print("CAPTCHA OCR features will be limited")
        print("Install Tesseract OCR for full functionality")
        return False

def run_tests():
    """Run application tests"""
    print("\n🧪 Running application tests...")
    
    try:
        # Run the test script
        result = subprocess.run([sys.executable, 'test_app.py'], 
                              capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        return False

def start_application():
    """Start the Flask application"""
    print("\n🚀 Starting Court Data Fetcher...")
    print("=" * 50)
    
    # Get the current directory and src directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(current_dir, 'src')
    
    # Add both current directory and src directory to Python path
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    
    # Set environment variables
    os.environ['FLASK_ENV'] = 'development'
    os.environ['PYTHONPATH'] = f"{current_dir}{os.pathsep}{src_dir}"
    
    try:
        # Change to src directory for relative imports
        original_cwd = os.getcwd()
        os.chdir(src_dir)
        
        # Import and run the app
        from app import app
        
        print("🌐 Application starting on http://localhost:5000")
        print("📋 Features available:")
        print("   - Case search with CAPTCHA bypass")
        print("   - PDF download proxy")
        print("   - Real-time statistics")
        print("   - Comprehensive logging")
        print("\n⚠️ Press Ctrl+C to stop the server")
        print("=" * 50)
        
        app.run(host='0.0.0.0', port=5000, debug=True)
        
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're running from the court_data_fetcher directory")
        print("2. Check that all dependencies are installed: pip install -r requirements.txt")
        print("3. Try running directly: cd src && python app.py")
    except Exception as e:
        print(f"\n❌ Application failed to start: {e}")
        print(f"Error type: {type(e).__name__}")
        print("\nTroubleshooting:")
        print("1. Check that all dependencies are installed")
        print("2. Verify Playwright browsers are available")
        print("3. Check the logs for detailed error information")
        print("4. Try running: python install.py")
    finally:
        # Restore original working directory
        try:
            os.chdir(original_cwd)
        except:
            pass

def main():
    """Main startup routine"""
    print("🏛️ Court Data Fetcher - Startup Script")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Please install missing packages.")
        return False
    
    # Check Playwright
    playwright_ok = check_playwright()
    
    # Check Tesseract (optional)
    tesseract_ok = check_tesseract()
    
    # Run tests
    print("\n" + "=" * 50)
    tests_ok = run_tests()
    
    if not tests_ok:
        print("\n⚠️ Some tests failed, but you can still try running the application.")
        response = input("Continue anyway? (y/N): ").lower().strip()
        if response != 'y':
            return False
    
    # Start application
    if playwright_ok:
        start_application()
    else:
        print("\n❌ Cannot start application without Playwright browsers.")
        print("Please run: playwright install chromium")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 Startup cancelled by user")
        sys.exit(0)