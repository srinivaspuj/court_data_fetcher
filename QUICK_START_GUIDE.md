# 🚀 Quick Start Guide - Court Data Fetcher

## Fast Setup (Simplified Version)

This guide helps you get the Court Data Fetcher running quickly with minimal dependencies.

### 1. Install Dependencies

```bash
pip install flask flask-sqlalchemy requests colorlog
```

Or use the minimal requirements:
```bash
pip install -r requirements_minimal.txt
```

### 2. Start the Application

```bash
python simple_start.py
```

### 3. Access the Application

Open your browser and go to: **http://localhost:5000**

## 🎯 Features Available

- **Case Search Form**: Select case type, enter case number and year
- **Mock Data Generation**: Returns realistic sample case data
- **PDF Download Simulation**: Shows how PDF downloads would work
- **Statistics API**: View application usage stats
- **Error Handling**: User-friendly error messages

## 📋 How to Use

1. **Select Case Type**: Choose from dropdown (e.g., "WP(C) - Writ Petition (Civil)")
2. **Enter Case Number**: Input numeric case number (e.g., "1234")
3. **Select Year**: Choose filing year (2000-2024)
4. **Enter CAPTCHA**: The displayed number (automatically generated)
5. **Click Submit**: Get instant results

## 🔧 Troubleshooting

### Common Issues:

**"Flask not found"**
```bash
pip install flask
```

**"Import Error"**
- Make sure you're in the `court_data_fetcher` directory
- Try: `cd src && python app.py`

**"Port already in use"**
- Close other applications using port 5000
- Or edit `simple_start.py` to use a different port

### Alternative Start Methods:

**Method 1: Direct app run**
```bash
cd src
python app.py
```

**Method 2: Quick start**
```bash
python quick_start.py
```

**Method 3: Simple start (recommended)**
```bash
python simple_start.py
```

## 📊 Sample Data

The simplified version generates realistic mock data including:

- **Case Parties**: Sample petitioner vs respondent names
- **Hearing Dates**: Upcoming court dates with times
- **Judge Information**: Assigned judge names
- **Case Status**: Current case status
- **PDF Links**: Mock order/judgment download links

## 🔄 Upgrading to Full Version

To enable real court website scraping:

1. Install full dependencies:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. Replace `SimpleCaseFetcher` with `CourtCaseFetcher` in `app.py`

3. Configure CAPTCHA bypass settings in `config.py`

## 📝 Notes

- This simplified version uses **mock data** for demonstration
- Real court integration requires additional setup
- All features work except actual court website scraping
- Database logging is fully functional
- Perfect for testing and development

## 🆘 Need Help?

1. Check this guide first
2. Look at error messages in the terminal
3. Try the troubleshooting steps above
4. Ensure Python 3.8+ is installed

---

**Ready to start?** Run `python simple_start.py` and visit http://localhost:5000