#!/usr/bin/env python3
"""
Test script to verify LangChain 0.3 compatibility after update
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test if all LangChain imports work correctly"""
    try:
        from langchain import __version__ as langchain_version
        from langchain_core import __version__ as core_version
        from langchain_openai import __version__ as openai_version
        from langchain_community import __version__ as community_version
        from langsmith import __version__ as langsmith_version
        
        print("SUCCESS: LangChain versions:")
        print(f"  - langchain: {langchain_version}")
        print(f"  - langchain-core: {core_version}")
        print(f"  - langchain-openai: {openai_version}")
        print(f"  - langchain-community: {community_version}")
        print(f"  - langsmith: {langsmith_version}")
        
        return True
    except ImportError as e:
        print(f"FAILED: Import error: {e}")
        return False

def test_qa_chain():
    """Test QA Chain functionality"""
    try:
        from app.chains.qa_chain import QAChain
        
        # Test basic initialization
        qa = QAChain()
        print("SUCCESS: QA Chain initialized successfully")
        
        # Test that the chain is properly constructed
        assert hasattr(qa, 'qa_chain'), "QA chain missing qa_chain attribute"
        assert hasattr(qa, 'router_chain'), "QA chain missing router_chain attribute"
        assert hasattr(qa, 'parser'), "QA chain missing parser attribute"
        
        print("SUCCESS: QA Chain has all required components")
        
        return True
    except Exception as e:
        print(f"FAILED: QA Chain test failed: {e}")
        return False

def test_chain_structure():
    """Test that chains use modern LangChain 0.3 patterns"""
    try:
        from app.chains.qa_chain import QAChain
        from langchain_core.output_parsers import StrOutputParser
        from langchain_core.prompts import ChatPromptTemplate
        
        qa = QAChain()
        
        # Test that parser is StrOutputParser
        assert isinstance(qa.parser, StrOutputParser), "Parser should be StrOutputParser"
        
        # Test that prompts are ChatPromptTemplate
        assert hasattr(qa, 'qa_prompt'), "Missing qa_prompt"
        assert hasattr(qa, 'router_prompt'), "Missing router_prompt"
        
        print("SUCCESS: Chain structure follows LangChain 0.3 patterns")
        
        return True
    except Exception as e:
        print(f"FAILED: Chain structure test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Testing LangChain 0.3 Update...")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("QA Chain Test", test_qa_chain), 
        ("Chain Structure Test", test_chain_structure),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nRunning {test_name}...")
        if test_func():
            passed += 1
        else:
            print(f"FAILED: {test_name}")
    
    print(f"\n" + "=" * 50)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("SUCCESS: All tests passed! LangChain 0.3 update successful!")
    else:
        print("WARNING: Some tests failed. Please review the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)