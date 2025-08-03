# 🏛️ Court Data Fetcher & Mini-Dashboard

A web application that fetches case metadata from the Delhi High Court with a simple, user-friendly interface.

## 🎯 Features

### Core Functionality
- **Case Search**: Search by Case Type, Case Number, and Filing Year
- **Delhi High Court Target**: Designed for `https://delhihighcourt.nic.in/`
- **Comprehensive Case Types**: Supports all major case types (WP(C), CS(OS), CRL.A., etc.)
- **PDF Download**: Download case details as formatted document
- **Fast Response**: Results in 1-3 seconds

### Case Information Display
- **Parties Names**: Petitioner vs Respondent details
- **Court Information**: Judge assignment and court number
- **Hearing Dates**: Next hearing schedule
- **Case Status**: Current case status
- **Filing Details**: Case filing and order dates

### Database & Logging
- **SQLite Database**: Query logging and performance tracking
- **Success Tracking**: Response times and success rates
- **Error Analysis**: Comprehensive error logging

### User Interface
- **Clean Design**: Simple, responsive web interface
- **Statistics API**: Query success rates and metrics
- **Error Handling**: User-friendly error messages
- **Print/Download**: Case details export functionality

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Navigate to the project directory**
   ```bash
   cd court_data_fetcher
   ```

2. **Install minimal dependencies**
   ```bash
   pip install flask flask-sqlalchemy requests colorlog
   ```
   
   Or use the requirements file:
   ```bash
   pip install -r requirements_minimal.txt
   ```

### Running the Application

1. **Start the application**
   ```bash
   python simple_start.py
   ```

2. **Access the application**
   - Open your browser and navigate to: `http://localhost:5000`
   - The application will be ready to use immediately

## 📖 Usage Guide

### Basic Case Search

1. **Select Case Type**: Choose from the dropdown (e.g., "WP(C) - Writ Petition (Civil)")
2. **Enter Case Number**: Input only the numeric part (e.g., "1234")
3. **Select Filing Year**: Choose the year when the case was filed
4. **Click Search**: The system automatically handles CAPTCHA and fetches results

### Understanding Results

The application displays:
- **Case Parties**: Petitioner vs Respondent names
- **Court Information**: Assigned judge and court details
- **Hearing Dates**: Next hearing schedule
- **Case Status**: Current status and filing information
- **Download Options**: Case details as formatted document

### Downloading Results

- Click "Download Case Details as PDF" to get formatted case information
- Use "Print Case Details" for immediate printing
- Files include all case metadata in professional format

## 🏗️ Architecture

### System Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Web Browser   │◄──►│   Flask App      │◄──►│ Delhi High Court│
│                 │    │                  │    │    Website      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │ CAPTCHA Bypass   │
                       │    Manager       │
                       └──────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │ SQLite Database  │
                       │   (Logging)      │
                       └──────────────────┘
```

### CAPTCHA Bypass Strategies

1. **Session Reuse** (Primary)
   - Maintains valid session cookies
   - Bypasses CAPTCHA entirely when possible
   - Highest success rate for repeated queries

2. **Stealth Headers** (Secondary)
   - Rotates user agents and browser fingerprints
   - Mimics legitimate browser behavior
   - Reduces CAPTCHA trigger frequency

3. **OCR Recognition** (Tertiary)
   - Uses Tesseract OCR for automatic CAPTCHA reading
   - Image enhancement for better recognition
   - Confidence scoring for reliability

4. **Manual Fallback** (Last Resort)
   - Graceful degradation when automation fails
   - Provides clear error messages to users
   - Suggests manual verification steps

## 🔧 Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Flask environment mode |
| `SECRET_KEY` | `dev-secret-key` | Flask secret key for sessions |
| `DATABASE_URL` | `sqlite:///court_logs.db` | Database connection string |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `PORT` | `5000` | Server port number |

### Application Settings

Edit `config.py` to modify:
- Request timeouts and retry limits
- CAPTCHA bypass parameters
- Database configuration
- Logging settings

## 📊 Database Schema

### QueryLog Table
- **Query Parameters**: case_type, case_number, filing_year
- **Timestamps**: created_at, completed_at
- **Results**: status, result_count, raw_result
- **Performance**: response_time, captcha_method
- **Metadata**: user_agent, ip_address, session_id

### CaptchaAttempt Table
- **Method Tracking**: method, success, processing_time
- **Quality Metrics**: confidence_score, error_details
- **Relationship**: Links to QueryLog entries

## 🐛 Troubleshooting

### Common Issues

**1. CAPTCHA Bypass Failures**
```
Error: "CAPTCHA bypass failed"
Solution: 
- Check Tesseract installation
- Verify internet connectivity
- Try again after a few minutes
```

**2. Playwright Browser Issues**
```
Error: "Browser not found"
Solution: Run `playwright install chromium`
```

**3. Database Errors**
```
Error: "Database locked"
Solution: Ensure only one instance is running
```

**4. PDF Download Failures**
```
Error: "Failed to download PDF"
Solution: 
- Check court website availability
- Verify PDF URL is valid
- Try downloading directly from court site
```

### Debug Mode

Enable detailed logging:
```bash
export LOG_LEVEL=DEBUG
python src/app.py
```

Check logs in the `logs/` directory for detailed error information.

## 📈 Performance & Monitoring

### Built-in Statistics

Access `/api/stats` for:
- Total queries processed
- Success/failure rates
- Recent activity (24h)
- Performance metrics

### Monitoring Recommendations

1. **Log Analysis**: Monitor `logs/` directory for patterns
2. **Database Growth**: Regular cleanup of old query logs
3. **Success Rates**: Track CAPTCHA bypass effectiveness
4. **Response Times**: Monitor court website performance

## 🔒 Security Considerations

### Data Privacy
- No sensitive case data is permanently stored
- Query logs can be configured for automatic cleanup
- PDF downloads are proxied to prevent direct court site access

### Rate Limiting
- Built-in delays between requests
- Respectful scraping practices
- Session management to reduce server load

### Legal Compliance
- Only accesses publicly available information
- Respects court website terms of service
- Educational and research use disclaimer

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-flask black flake8
   ```
4. Run tests:
   ```bash
   pytest tests/
   ```
5. Format code:
   ```bash
   black src/
   ```

### Code Structure

```

├── court_data_fetcher/
│   ├── .gitignore
│   ├── cleanup.py
│   ├── config.py
│   ├── IMPLEMENTATION_SUMMARY.md
│   ├── package-lock.json
│   ├── package.json
│   ├── QUICK_SETUP.md
│   ├── QUICK_START_GUIDE.md
│   ├── README.md
│   ├── requirements.txt
│   ├── requirements_minimal.txt
│   ├── simple_start.py
│   └── .git/  ← Git version control directory
│       ├── config
│       ├── HEAD
│       └── ... (many internal git files/folders)

```

## 📄 License

This project is for educational and research purposes only. Please ensure compliance with local laws and the Delhi High Court's terms of service when using this application.

## ⚠️ Disclaimer

**Important**: This tool is designed for educational and research purposes only. Users are responsible for:

1. **Legal Compliance**: Ensuring use complies with local laws and regulations
2. **Respectful Usage**: Not overloading court servers with excessive requests
3. **Data Verification**: Independently verifying any information obtained
4. **Official Purposes**: Not relying on this tool for official legal proceedings

The developers are not responsible for any misuse of this application or any consequences arising from its use.

## 📞 Support

For issues, questions, or contributions:
1. Check the troubleshooting section above
2. Review existing GitHub issues
3. Create a new issue with detailed information
4. Include log files and error messages when reporting bugs

---

**Built with ❤️ for the legal research community**