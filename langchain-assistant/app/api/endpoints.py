import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from app.models.schemas import (
    ChatRequest, ChatResponse, HealthResponse, ErrorResponse
)
from app.services.chat_service import chat_service
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        logger.info(f"Chat request received for chat_id: {request.chat_id}")
        
        response = await chat_service.process_message(request)
        
        if not response.success:
            logger.warning(f"Chat request failed: {response.error}")
        
        return response
        
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/chat/{chat_id}/history")
async def get_chat_history(chat_id: str):
    try:
        logger.info(f"Chat history requested for chat_id: {chat_id}")
        
        result = chat_service.get_chat_history(chat_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["error"]
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.delete("/chat/{chat_id}/history")
async def clear_chat_history(chat_id: str):
    try:
        logger.info(f"Clear chat history requested for chat_id: {chat_id}")
        
        result = chat_service.clear_chat_history(chat_id)
        
        if not result["success"]:
            raise HTTPException(
                status_code=400,
                detail=result["error"]
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing chat history: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/health", response_model=HealthResponse)
async def health_check():
    try:
        result = chat_service.health_check()
        
        status_code = 200 if result["success"] and result["status"] == "healthy" else 503
        
        return JSONResponse(
            status_code=status_code,
            content={
                "status": result["status"],
                "database_connected": result["database_connected"],
                "redis_connected": result["redis_connected"],
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        logger.error(f"Error in health check: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database_connected": False,
                "redis_connected": False,
                "timestamp": datetime.now().isoformat()
            }
        )

@router.get("/info")
async def get_info():
    return {
        "application": "LangChain SQL Assistant",
        "version": "1.0.0",
        "description": "Chat assistant with SQL Server integration using LangChain",
        "endpoints": {
            "chat": "POST /api/chat",
            "history": "GET /api/chat/{chat_id}/history",
            "clear_history": "DELETE /api/chat/{chat_id}/history",
            "health": "GET /api/health",
            "info": "GET /api/info",
            "test-openai": "POST /api/test-openai"
        }
    }

@router.post("/test-openai")
async def test_openai_direct(request: dict):
    """Direct OpenAI API test endpoint"""
    try:
        from langchain_openai import ChatOpenAI
        from app.core.config import settings
        
        logger.info(f"Testing direct OpenAI call with model: {settings.openai_model}")
        logger.info(f"API Key (first 10 chars): {settings.openai_api_key[:10]}...")
        
        llm = ChatOpenAI(
            openai_api_key=settings.openai_api_key,
            model_name=settings.openai_model,
            temperature=settings.openai_temperature
        )
        
        test_message = request.get("message", "Hello, this is a test message")
        
        # Direct invoke without chains
        response = llm.invoke(test_message)
        
        return {
            "success": True,
            "response": response.content,
            "model_used": settings.openai_model,
            "temperature": settings.openai_temperature
        }
        
    except Exception as e:
        logger.error(f"Direct OpenAI test failed: {e}")
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__
        }

