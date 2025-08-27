import json
import logging
from typing import List, Optional, Dict, Any
import redis
from app.core.config import settings

logger = logging.getLogger(__name__)

class RedisClient:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.redis_client = None
            self.initialized = True
            self._connect()
    
    def _connect(self):
        try:
            self.redis_client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            
            self.redis_client.ping()
            logger.info("Redis connection established successfully")
            
        except redis.RedisError as e:
            logger.warning(f"Redis connection failed: {e}. Chat history will not be persisted.")
            self.redis_client = None
        except Exception as e:
            logger.error(f"Unexpected error connecting to Redis: {e}")
            self.redis_client = None
    
    def is_connected(self) -> bool:
        if self.redis_client is None:
            return False
        try:
            self.redis_client.ping()
            return True
        except:
            return False
    
    def get_chat_history(self, chat_id: str) -> List[Dict[str, Any]]:
        if not self.is_connected():
            return []
        
        try:
            key = f"chat_history:{chat_id}"
            history_json = self.redis_client.get(key)
            
            if history_json:
                return json.loads(history_json)
            return []
            
        except (redis.RedisError, json.JSONDecodeError) as e:
            logger.error(f"Error retrieving chat history for {chat_id}: {e}")
            return []
    
    def save_chat_history(self, chat_id: str, messages: List[Dict[str, Any]], ttl_hours: int = 24):
        if not self.is_connected():
            logger.warning("Redis not connected. Chat history not saved.")
            return False
        
        try:
            key = f"chat_history:{chat_id}"
            
            limited_messages = messages[-settings.max_context_messages:]
            
            self.redis_client.setex(
                key,
                ttl_hours * 3600,
                json.dumps(limited_messages)
            )
            
            logger.debug(f"Chat history saved for {chat_id}")
            return True
            
        except (redis.RedisError, json.JSONEncodeError) as e:
            logger.error(f"Error saving chat history for {chat_id}: {e}")
            return False
    
    def add_message_to_history(self, chat_id: str, role: str, content: str, query: Optional[str] = None):
        current_history = self.get_chat_history(chat_id)
        
        message = {
            "role": role,
            "content": content,
            "timestamp": self._get_timestamp()
        }
        
        if query:
            message["query_executed"] = query
        
        current_history.append(message)
        
        self.save_chat_history(chat_id, current_history)
    
    def clear_chat_history(self, chat_id: str) -> bool:
        if not self.is_connected():
            return False
        
        try:
            key = f"chat_history:{chat_id}"
            self.redis_client.delete(key)
            logger.info(f"Chat history cleared for {chat_id}")
            return True
            
        except redis.RedisError as e:
            logger.error(f"Error clearing chat history for {chat_id}: {e}")
            return False
    
    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()
    
    def close(self):
        if self.redis_client:
            self.redis_client.close()
            logger.info("Redis connection closed")

redis_client = RedisClient()