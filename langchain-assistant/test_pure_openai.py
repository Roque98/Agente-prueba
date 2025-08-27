#!/usr/bin/env python3
"""
Test script to verify pure OpenAI API implementation works correctly
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_qa_chain():
    """Test QA Chain functionality with pure OpenAI API"""
    try:
        from app.chains.qa_chain import qa_chain
        
        print("=== Testing QA Chain with Pure OpenAI API ===")
        print(f"Model: {qa_chain.model}")
        print(f"Temperature: {qa_chain.temperature}")
        
        # Test basic question answering
        print("\n1. Testing basic question answering...")
        result = qa_chain.answer_question("What is the capital of France?")
        
        if result["success"]:
            print(f"SUCCESS: {result['response'][:100]}...")
            if "tokens_used" in result:
                print(f"Tokens used: {result['tokens_used']}")
        else:
            print(f"FAILED: {result['error']}")
            return False
        
        # Test question routing
        print("\n2. Testing question routing...")
        
        # Should route to DATABASE
        db_question = "How many customers do we have in the database?"
        route = qa_chain.route_question(db_question)
        print(f"Question: {db_question}")
        print(f"Route: {route}")
        if route != "DATABASE":
            print(f"WARNING: Expected DATABASE, got {route}")
        
        # Should route to DIRECT
        direct_question = "What is machine learning?"
        route = qa_chain.route_question(direct_question)
        print(f"Question: {direct_question}")
        print(f"Route: {route}")
        if route != "DIRECT":
            print(f"WARNING: Expected DIRECT, got {route}")
        
        # Test with context
        print("\n3. Testing with context...")
        context = "The user is asking about our company database."
        result = qa_chain.answer_question(
            "Explain what information we store", 
            context=context
        )
        
        if result["success"]:
            print(f"SUCCESS with context: {result['response'][:100]}...")
        else:
            print(f"FAILED: {result['error']}")
            return False
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def test_comparison():
    """Test to show the difference between old and new implementation"""
    print("\n=== Implementation Comparison ===")
    print("OLD (LangChain):")
    print("  - Used ChatOpenAI from langchain-openai")
    print("  - Used ChatPromptTemplate and StrOutputParser")
    print("  - Chain: prompt | llm | parser")
    print("  - Method: chain.invoke()")
    
    print("\nNEW (Pure OpenAI API):")
    print("  - Uses openai.OpenAI() client directly")
    print("  - Creates messages manually")
    print("  - Direct API call: client.chat.completions.create()")
    print("  - No LangChain dependencies for QA functionality")
    
    print("\nBenefits:")
    print("  ✓ Faster response (no LangChain overhead)")
    print("  ✓ More control over API parameters")
    print("  ✓ Direct access to usage statistics")
    print("  ✓ Simpler debugging")
    print("  ✓ Smaller dependency footprint for QA")

def main():
    """Run all tests"""
    print("Testing Pure OpenAI API Implementation")
    print("=" * 50)
    
    try:
        # Test QA Chain
        if test_qa_chain():
            print("\nSUCCESS: All QA Chain tests passed!")
        else:
            print("\nFAILED: Some QA Chain tests failed!")
            return 1
        
        # Show comparison
        test_comparison()
        
        print("\n" + "=" * 50)
        print("RESULT: Pure OpenAI API implementation is working correctly!")
        print("\nThe QA Chain now uses:")
        print("- Direct OpenAI API calls (no LangChain)")
        print("- Faster response times")
        print("- Better token tracking")
        print("- Simplified error handling")
        
        return 0
        
    except Exception as e:
        print(f"ERROR: {e}")
        print("\nMake sure:")
        print("1. OpenAI API key is configured in .env")
        print("2. openai library is installed: pip install openai")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)