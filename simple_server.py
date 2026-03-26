#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
from app import initialize_system

def main():
    """Simple server startup without eventlet"""
    # Load environment variables
    load_dotenv()
    
    print("Starting Graph-Based Data Modeling and Query System...")
    print("=" * 60)
    
    # Check if dataset exists
    data_path = os.path.join(os.getcwd(), 'sap-order-to-cash-dataset', 'sap-o2c-data')
    if not os.path.exists(data_path):
        print(f"Error: Dataset not found at {data_path}")
        print("Please ensure the dataset is properly extracted.")
        sys.exit(1)
    
    # Check for Gemini API key
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key or api_key == 'your-gemini-api-key-here':
        print("Warning: GEMINI_API_KEY not set or using default value.")
        print("Please set your Google Gemini API key in .env file:")
        print("  GEMINI_API_KEY=your-actual-api-key")
        print()
        print("The application will start, but LLM queries will fail.")
        print()
    
    try:
        # Initialize system
        print("Initializing graph system...")
        stats = initialize_system()
        
        print("System initialized successfully!")
        print(f"Graph contains {stats['total_nodes']} nodes and {stats['total_edges']} edges")
        print()
        print("Starting web server...")
        print("Access the application at: http://localhost:5000")
        print("Press Ctrl+C to stop the server")
        print("=" * 60)
        
        # Import and run Flask app with standard server
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
        
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
