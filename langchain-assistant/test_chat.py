import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import db_manager
from app.core.redis_client import redis_client
from app.services.chat_service import chat_service
from app.models.schemas import ChatRequest

async def test_basic_functionality():
    print("🧪 Testing LangChain SQL Assistant")
    print("=" * 50)
    
    # Test 1: Database connection
    print("1. Testing database connection...")
    db_connected = db_manager.test_connection()
    print(f"   Database connected: {'✅' if db_connected else '❌'}")
    
    # Test 2: Redis connection
    print("2. Testing Redis connection...")
    redis_connected = redis_client.is_connected()
    print(f"   Redis connected: {'✅' if redis_connected else '❌'}")
    
    # Test 3: Health check
    print("3. Testing health check...")
    health = chat_service.health_check()
    print(f"   Health status: {health['status']} {'✅' if health['success'] else '❌'}")
    
    # Test 4: Direct question (no database)
    print("4. Testing direct question...")
    try:
        request = ChatRequest(chat_id="test_user", message="What is SQL Server?")
        response = await chat_service.process_message(request)
        print(f"   Response received: {'✅' if response.success else '❌'}")
        print(f"   Response: {response.response[:100]}...")
    except Exception as e:
        print(f"   Error: ❌ {e}")
    
    # Test 5: Database question (if connected)
    if db_connected:
        print("5. Testing database question...")
        try:
            request = ChatRequest(chat_id="test_user", message="Show me all table names")
            response = await chat_service.process_message(request)
            print(f"   Response received: {'✅' if response.success else '❌'}")
            print(f"   Query executed: {response.query_executed}")
            print(f"   Response: {response.response[:100]}...")
        except Exception as e:
            print(f"   Error: ❌ {e}")
    else:
        print("5. Skipping database test (no connection)")
    
    # Test 6: Chat history
    print("6. Testing chat history...")
    try:
        history = chat_service.get_chat_history("test_user")
        print(f"   History retrieved: {'✅' if history['success'] else '❌'}")
        print(f"   Messages count: {history.get('total_messages', 0)}")
    except Exception as e:
        print(f"   Error: ❌ {e}")
    
    print("\n🎉 Testing completed!")

if __name__ == "__main__":
    asyncio.run(test_basic_functionality())