#!/usr/bin/env python3
"""
Court Data Fetcher - Installation Script
Helps install required dependencies and setup the environment
"""

import sys
import subprocess
import os

def run_command(command, description):
    """Run a command and return success status"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} is not compatible")
        print("Please install Python 3.8 or higher")
        return False

def install_python_packages():
    """Install Python packages from requirements.txt"""
    print("\n📦 Installing Python packages...")
    
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found")
        return False
    
    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        print("⚠️ Pip upgrade failed, continuing anyway...")
    
    # Install requirements
    return run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing Python packages")

def install_playwright_browsers():
    """Install Playwright browsers"""
    print("\n🌐 Installing Playwright browsers...")
    return run_command("playwright install chromium", "Installing Chromium browser")

def check_tesseract():
    """Check if Tesseract is available and provide installation instructions"""
    print("\n👁️ Checking Tesseract OCR...")
    
    try:
        import pytesseract
        version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract OCR v{version} is already installed")
        return True
    except Exception:
        print("⚠️ Tesseract OCR not found")
        print("\n📋 Tesseract Installation Instructions:")
        print("=" * 50)
        
        if sys.platform.startswith('win'):
            print("Windows:")
            print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
            print("2. Install the executable")
            print("3. Add to PATH environment variable")
        elif sys.platform.startswith('darwin'):
            print("macOS:")
            print("brew install tesseract")
        elif sys.platform.startswith('linux'):
            print("Ubuntu/Debian:")
            print("sudo apt-get install tesseract-ocr")
            print("\nCentOS/RHEL:")
            print("sudo yum install tesseract")
        
        print("\n⚠️ OCR CAPTCHA bypass will be limited without Tesseract")
        print("The application will still work with other bypass methods")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = ['logs', 'src/instance']
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Created directory: {directory}")
        except Exception as e:
            print(f"⚠️ Could not create directory {directory}: {e}")
    
    return True

def run_tests():
    """Run basic tests to verify installation"""
    print("\n🧪 Running installation tests...")
    
    try:
        # Test imports
        print("Testing imports...")
        import flask
        print("✅ Flask imported successfully")
        
        import playwright
        print("✅ Playwright imported successfully")
        
        try:
            import pytesseract
            print("✅ Pytesseract imported successfully")
        except ImportError:
            print("⚠️ Pytesseract not available (OCR features limited)")
        
        try:
            from PIL import Image
            print("✅ PIL imported successfully")
        except ImportError:
            print("⚠️ PIL not available (image processing limited)")
        
        # Test Playwright browser
        print("Testing Playwright browser...")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            browser.close()
        print("✅ Playwright browser test successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False

def main():
    """Main installation routine"""
    print("🏛️ Court Data Fetcher - Installation Script")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    create_directories()
    
    # Install Python packages
    if not install_python_packages():
        print("\n❌ Python package installation failed")
        print("You may need to run this script with administrator privileges")
        return False
    
    # Install Playwright browsers
    if not install_playwright_browsers():
        print("\n❌ Playwright browser installation failed")
        print("You can try running 'playwright install chromium' manually")
        return False
    
    # Check Tesseract (optional)
    tesseract_available = check_tesseract()
    
    # Run tests
    if not run_tests():
        print("\n⚠️ Some tests failed, but the application might still work")
    
    # Final summary
    print("\n" + "=" * 50)
    print("🎉 INSTALLATION SUMMARY")
    print("=" * 50)
    print("✅ Python packages installed")
    print("✅ Playwright browsers installed")
    
    if tesseract_available:
        print("✅ Tesseract OCR available")
    else:
        print("⚠️ Tesseract OCR not available (optional)")
    
    print("\n🚀 Next Steps:")
    print("1. Run: python start.py")
    print("2. Open: http://localhost:5000")
    print("3. Start searching court cases!")
    
    print("\n📚 Documentation:")
    print("- README.md: Complete setup and usage guide")
    print("- IMPLEMENTATION_SUMMARY.md: Technical details")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n✅ Installation completed successfully!")
        else:
            print("\n❌ Installation failed. Please check the errors above.")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n👋 Installation cancelled by user")
        sys.exit(0)