#!/usr/bin/env python3
import os
import sys

# Add backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app, initialize_app

if __name__ == '__main__':
    # Initialize the application
    initialize_app()
    
    # Get port from environment variable or use default
    port = int(os.environ.get('PORT', 8080))
    
    # Run the application
    app.run(host='0.0.0.0', port=port, debug=False)
else:
    # For WSGI servers like gunicorn
    initialize_app()