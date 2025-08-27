#!/usr/bin/env python3
"""
Quick Start Script
Run this file to test all examples and verify the installation
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_installation():
    """Test if all dependencies are installed correctly"""
    try:
        import langchain
        import langchain_openai
        import langchain_core
        from dotenv import load_dotenv
        print("✅ All dependencies installed successfully")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def test_config():
    """Test configuration setup"""
    try:
        from src.config import config
        config.validate()
        print(f"✅ Configuration valid - Using model: {config.OPENAI_MODEL}")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        print("Make sure to:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to .env")
        return False

def run_quick_test():
    """Run a quick test of basic functionality"""
    try:
        from src.basic_chat import SimplePromptExample
        
        print("🧪 Running quick test...")
        simple_bot = SimplePromptExample()
        response = simple_bot.ask_question("Say 'Hello, LangChain 0.3!' in Spanish")
        
        print(f"Test Response: {response}")
        print("✅ Basic functionality working")
        return True
        
    except Exception as e:
        print(f"❌ Quick test failed: {e}")
        return False

def main():
    """Main function to run all tests"""
    print("🚀 LangChain 0.3 Basic Example - Quick Start")
    print("=" * 60)
    
    # Test 1: Dependencies
    print("\n1. Testing dependencies...")
    if not test_installation():
        return 1
    
    # Test 2: Configuration
    print("\n2. Testing configuration...")
    if not test_config():
        return 1
    
    # Test 3: Basic functionality
    print("\n3. Testing basic functionality...")
    if not run_quick_test():
        return 1
    
    print("\n" + "=" * 60)
    print("🎉 All tests passed! Your setup is ready.")
    print("\nNext steps:")
    print("📁 cd src")
    print("💬 python interactive_chat.py    # Start interactive chat")
    print("📋 python basic_chat.py          # Run basic examples")
    print("🚀 python advanced_examples.py   # Run advanced examples")
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)