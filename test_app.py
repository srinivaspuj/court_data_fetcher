#!/usr/bin/env python3
"""
Simple test script to verify Court Data Fetcher functionality
"""

import sys
import os
import time

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported successfully"""
    print("🔍 Testing imports...")
    
    try:
        from config import config
        print("✅ Config module imported successfully")
    except ImportError as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    try:
        from src.logger import setup_logger
        print("✅ Logger module imported successfully")
    except ImportError as e:
        print(f"❌ Logger import failed: {e}")
        return False
    
    try:
        from src.db_config import init_db, QueryLog, CaptchaAttempt
        print("✅ Database module imported successfully")
    except ImportError as e:
        print(f"❌ Database import failed: {e}")
        return False
    
    try:
        from src.captcha_bypass import CaptchaBypassManager
        print("✅ CAPTCHA bypass module imported successfully")
    except ImportError as e:
        print(f"❌ CAPTCHA bypass import failed: {e}")
        return False
    
    try:
        from src.fetch_case_details import CourtCaseFetcher, fetch_case_data
        print("✅ Case fetcher module imported successfully")
    except ImportError as e:
        print(f"❌ Case fetcher import failed: {e}")
        return False
    
    try:
        from src.app import create_app
        print("✅ Flask app module imported successfully")
    except ImportError as e:
        print(f"❌ Flask app import failed: {e}")
        return False
    
    return True

def test_logger():
    """Test logger functionality"""
    print("\n📝 Testing logger...")
    
    try:
        from src.logger import setup_logger
        logger = setup_logger('test_logger')
        logger.info("Test log message")
        print("✅ Logger working correctly")
        return True
    except Exception as e:
        print(f"❌ Logger test failed: {e}")
        return False

def test_database():
    """Test database functionality"""
    print("\n🗄️ Testing database...")
    
    try:
        from flask import Flask
        from src.db_config import init_db, QueryLog
        
        # Create test app
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # Initialize database
        init_db(app)
        
        with app.app_context():
            # Test creating a query log entry
            test_log = QueryLog(
                case_type='WP(C)',
                case_number='1234',
                filing_year='2023'
            )
            
            success = test_log.save()
            if success:
                print("✅ Database operations working correctly")
                return True
            else:
                print("❌ Database save operation failed")
                return False
                
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_flask_app():
    """Test Flask app creation"""
    print("\n🌐 Testing Flask app...")
    
    try:
        from src.app import create_app
        
        app = create_app('testing')
        
        with app.test_client() as client:
            # Test main page
            response = client.get('/')
            if response.status_code == 200:
                print("✅ Flask app main page accessible")
            else:
                print(f"❌ Flask app main page returned status {response.status_code}")
                return False
            
            # Test API stats endpoint
            response = client.get('/api/stats')
            if response.status_code == 200:
                print("✅ Flask app API endpoints working")
            else:
                print(f"❌ Flask app API returned status {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        return False

def test_case_types():
    """Test case types configuration"""
    print("\n📋 Testing case types...")
    
    try:
        from src.app import create_app
        
        app = create_app('testing')
        
        with app.app_context():
            # Check if case types are properly defined
            from src.app import CASE_TYPES
            
            if len(CASE_TYPES) > 0:
                print(f"✅ Found {len(CASE_TYPES)} case types configured")
                print("   Sample case types:")
                for i, (code, desc) in enumerate(list(CASE_TYPES.items())[:3]):
                    print(f"   - {code}: {desc}")
                return True
            else:
                print("❌ No case types configured")
                return False
                
    except Exception as e:
        print(f"❌ Case types test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Court Data Fetcher Tests\n")
    
    tests = [
        ("Import Tests", test_imports),
        ("Logger Tests", test_logger),
        ("Database Tests", test_database),
        ("Flask App Tests", test_flask_app),
        ("Case Types Tests", test_case_types),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print('='*50)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")
    
    print(f"\n{'='*50}")
    print(f"TEST SUMMARY")
    print('='*50)
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The application is ready to use.")
        print("\nTo start the application:")
        print("1. cd court_data_fetcher/src")
        print("2. python app.py")
        print("3. Open http://localhost:5000 in your browser")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)