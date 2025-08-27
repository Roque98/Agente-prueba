#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app.services.chat_service import chat_service
    
    print("Testing health check function...")
    result = chat_service.health_check()
    print(f"Result: {result}")
    
    from app.models.schemas import HealthResponse
    response = HealthResponse(
        status=result["status"],
        database_connected=result["database_connected"],
        redis_connected=result["redis_connected"]
    )
    print(f"HealthResponse created: {response}")
    print(f"Model dump: {response.model_dump()}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()