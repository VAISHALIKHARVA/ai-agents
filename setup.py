#!/usr/bin/env python3
"""
Setup script for AI Agent with Gemini
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def check_api_key():
    """Check if API key is configured"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⚠️  GEMINI_API_KEY environment variable not set!")
        print("   Please set it with: set GEMINI_API_KEY=your_actual_api_key")
        return False
    else:
        print("✅ GEMINI_API_KEY is configured!")
        return True

def main():
    print("🚀 Setting up AI Agent with Gemini...")
    
    # Install dependencies
    if not install_requirements():
        return
    
    # Check API key
    if not check_api_key():
        print("\n📝 To get your Gemini API key:")
        print("   1. Go to https://aistudio.google.com/app/apikey")
        print("   2. Create a new API key")
        print("   3. Set it as environment variable: set GEMINI_API_KEY=your_key")
        print("   4. Or update main.py line 7 with your actual key")
        return
    
    print("\n🎉 Setup complete! Run the app with:")
    print("   streamlit run main.py")

if __name__ == "__main__":
    main()
