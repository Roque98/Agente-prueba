import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api import endpoints
from app.core.config import settings
from app.core.database import db_manager
# from app.core.redis_client import redis_client  # Keep for reference
from app.core.sql_context_storage import sql_context_storage

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting LangChain SQL Assistant...")
    
    try:
        db_connected = db_manager.test_connection()
        sql_storage_connected = sql_context_storage.is_connected()
        
        logger.info(f"Database connected: {db_connected}")
        logger.info(f"SQL context storage connected: {sql_storage_connected}")
        
        if not db_connected:
            logger.warning("Database connection failed - some features may not work")
        
        if not sql_storage_connected:
            logger.warning("SQL context storage connection failed - chat history will not persist")
        
        yield
        
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise
    finally:
        logger.info("Shutting down LangChain SQL Assistant...")
        try:
            db_manager.close()
            sql_context_storage.close()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

app = FastAPI(
    title="LangChain SQL Assistant",
    description="Chat assistant with SQL Server integration using LangChain",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router, prefix="/api")

@app.get("/")
async def root():
    return {
        "message": "LangChain SQL Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server with log level: {settings.log_level}")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.log_level.upper() == "DEBUG" else False,
        log_level=settings.log_level.lower()
    )