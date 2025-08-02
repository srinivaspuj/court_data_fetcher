# 🚀 Quick Setup Guide - Court Data Fetcher

## ⚠️ Fixing Import Errors

If you're seeing import errors like "Import 'PIL' could not be resolved" or "Import 'pytesseract' could not be resolved", follow these steps:

### Step 1: Install Dependencies

**Option A: Automatic Installation (Recommended)**
```bash
cd court_data_fetcher
python install.py
```

**Option B: Manual Installation**
```bash
cd court_data_fetcher
pip install -r requirements.txt
playwright install chromium
```

### Step 2: Install Optional Dependencies

For full CAPTCHA bypass functionality, install these optional components:

**Tesseract OCR (for automatic CAPTCHA reading)**

- **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki) and add to PATH
- **macOS**: `brew install tesseract`
- **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr`

### Step 3: Verify Installation

```bash
python test_app.py
```

### Step 4: Start the Application

```bash
# Option 1: Simple startup (recommended if you get errors)
python run.py

# Option 2: Full startup with tests
python start.py

# Option 3: Direct startup
cd src && python app.py
```

## 🔧 Fixing Startup Errors

If you get errors when running `python start.py` around lines 138-140, try these alternatives:

### Option 1: Simple Startup (Recommended)
```bash
python run.py
```

### Option 2: Direct Startup
```bash
cd src
python app.py
```

### Option 3: Manual Setup
```bash
pip install flask flask-sqlalchemy playwright requests
cd src
python app.py
```

## 🔧 Troubleshooting Import Errors

### VS Code / Pylance Warnings

The import warnings you're seeing are from VS Code's Python language server (Pylance). They indicate that packages aren't installed in your current Python environment.

**Solutions:**

1. **Install packages in your current environment:**
   ```bash
   pip install flask flask-sqlalchemy playwright requests beautifulsoup4 pytesseract pillow colorlog
   ```

2. **Select correct Python interpreter in VS Code:**
   - Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS)
   - Type "Python: Select Interpreter"
   - Choose the interpreter where you installed the packages

3. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

### Common Issues

**Issue: "Python was not found"**
- Install Python 3.8+ from [python.org](https://python.org)
- Make sure Python is added to your system PATH

**Issue: "playwright not found"**
- Run: `pip install playwright`
- Then: `playwright install chromium`

**Issue: "PIL/Pillow not found"**
- Run: `pip install Pillow`

**Issue: "pytesseract not found"**
- Run: `pip install pytesseract`
- Install Tesseract OCR system binary (see Step 2 above)

## 🎯 Minimal Setup (Core Features Only)

If you want to run the application with minimal dependencies (without OCR CAPTCHA bypass):

```bash
pip install flask flask-sqlalchemy playwright requests beautifulsoup4
playwright install chromium
cd src
python app.py
```

The application will work with:
- ✅ Session reuse CAPTCHA bypass
- ✅ Stealth headers CAPTCHA bypass
- ✅ Manual fallback for complex CAPTCHAs
- ❌ OCR automatic CAPTCHA reading (requires PIL + pytesseract)

## 🚀 Quick Start Commands

```bash
# 1. Clone/navigate to project
cd court_data_fetcher

# 2. Install everything automatically
python install.py

# 3. Start the application
python start.py

# 4. Open in browser
# http://localhost:5000
```

## 📋 Verification Checklist

- [ ] Python 3.8+ installed
- [ ] All packages from requirements.txt installed
- [ ] Playwright Chromium browser installed
- [ ] Application starts without errors
- [ ] Web interface accessible at localhost:5000
- [ ] Can search for court cases
- [ ] PDF downloads work

## 🆘 Still Having Issues?

1. **Check Python version**: `python --version` (should be 3.8+)
2. **Check pip**: `pip --version`
3. **List installed packages**: `pip list`
4. **Run diagnostics**: `python test_app.py`
5. **Check logs**: Look in the `logs/` directory after running the app

## 📞 Support

The application is designed to work even with missing optional dependencies:

- **Without PIL/Pillow**: Image processing features disabled
- **Without pytesseract**: OCR CAPTCHA bypass disabled
- **Without Tesseract**: OCR features unavailable

The core functionality (session reuse, stealth headers, manual fallback) will still work perfectly!

---

**🎉 Once setup is complete, you'll have a fully functional Court Data Fetcher ready to search Delhi High Court cases!**