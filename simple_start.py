#!/usr/bin/env python3
"""
Simple Start Script - Minimal dependencies version
"""

import sys
import os

def main():
    print("🏛️ Court Data Fetcher - Simple Start")
    print("=" * 40)
    
    # Setup paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(current_dir, 'src')
    
    sys.path.insert(0, current_dir)
    sys.path.insert(0, src_dir)
    
    # Set environment
    os.environ['FLASK_ENV'] = 'development'
    os.environ['FLASK_DEBUG'] = '1'
    
    try:
        # Change to src directory
        os.chdir(src_dir)
        
        print("📦 Checking Flask...")
        try:
            import flask
            print("✅ Flask available")
        except ImportError:
            print("❌ Flask not found. Install with: pip install flask")
            return
        
        print("🚀 Starting application...")
        
        # Import and run
        from app import app
        
        print("🌐 Server: http://localhost:5000")
        print("📋 Features: Case search with mock data")
        print("⚠️  Press Ctrl+C to stop")
        print("=" * 40)
        
        # Run with minimal config
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=True,
            use_reloader=False,  # Avoid path issues
            threaded=True
        )
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("\n🔧 Quick Fix:")
        print("pip install flask flask-sqlalchemy")
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure you're in the court_data_fetcher directory")
        print("2. Install Flask: pip install flask")
        print("3. Try: cd src && python app.py")

if __name__ == "__main__":
    main()