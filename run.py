import sys
import os

def main():
    """Simple startup routine"""
    print("Court Data Fetcher - Simple Startup")
    print("=" * 50)
    
    # Get directories
    current_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(current_dir, 'src')
    
    # Add to Python path
    sys.path.insert(0, current_dir)
    sys.path.insert(0, src_dir)
    
    # Set environment
    os.environ['FLASK_ENV'] = 'development'
    # Disable reloader to avoid path issues
    os.environ['FLASK_DEBUG'] = '0'
    
    try:
        # Change to src directory
        os.chdir(src_dir)
        
        print("Importing Flask application...")
        # Import after path setup to ensure module can be found
        try:
            from app import app
            
            # Validate that we have a proper Flask app instance
            if not hasattr(app, 'run'):
                raise AttributeError("Imported object is not a Flask application instance")
                
        except ImportError as import_err:
            print(f"❌ Failed to import Flask app: {import_err}")
            print("🔧 Troubleshooting steps:")
            print("   - Ensure app.py exists in the src directory")
            print("   - Check for syntax errors in app.py")
            print("   - Verify all dependencies are installed")
            raise
        except AttributeError as attr_err:
            print(f"❌ Flask app validation failed: {attr_err}")
            print("🔧 Ensure app.py exports a valid Flask application instance")
            raise
        
        print("Application imported successfully")
        print("Starting server on http://localhost:5000")
        print("Press Ctrl+C to stop")
        print("=" * 50)
        
        # Start the app without reloader to avoid path issues
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        
    except ImportError as e:
        print(f"Import Error: {e}")
        print("\nQuick Fix:")
        print("1. Install dependencies: pip install flask flask-sqlalchemy playwright requests")
        print("2. Or run: pip install -r requirements.txt")
        print("3. Then try again: python run.py")
        
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the court_data_fetcher directory")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Check Python version: python --version (need 3.8+)")

if __name__ == "__main__":
    main()