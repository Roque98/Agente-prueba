import logging
from typing import List, Dict, Any, Optional
# from app.core.redis_client import redis_client  # Keep for reference
from app.core.sql_context_storage import sql_context_storage
from app.models.schemas import ChatMessage

logger = logging.getLogger(__name__)

class ContextManager:
    def __init__(self):
        # self.redis_client = redis_client  # Keep for reference
        self.storage = sql_context_storage

    def get_context(self, chat_id: str) -> List[ChatMessage]:
        try:
            history = self.storage.get_chat_history(chat_id)
            return [ChatMessage(**msg) for msg in history]
        except Exception as e:
            logger.error(f"Error getting context for {chat_id}: {e}")
            return []

    def add_message(self, chat_id: str, role: str, content: str, query: Optional[str] = None):
        try:
            self.storage.add_message_to_history(chat_id, role, content, query)
            logger.debug(f"Message added to context for {chat_id}")
        except Exception as e:
            logger.error(f"Error adding message to context for {chat_id}: {e}")

    def format_context_for_llm(self, chat_id: str, include_system_prompt: bool = True) -> str:
        try:
            messages = self.get_context(chat_id)
            
            if not messages:
                return ""

            context_parts = []
            
            if include_system_prompt:
                context_parts.append(
                    "Previous conversation context (consider this when responding):"
                )

            for msg in messages[-10:]:
                if msg.role == "user":
                    context_parts.append(f"User: {msg.content}")
                elif msg.role == "assistant":
                    context_parts.append(f"Assistant: {msg.content}")
                    if msg.query_executed:
                        context_parts.append(f"(Query executed: {msg.query_executed})")

            return "\n".join(context_parts)

        except Exception as e:
            logger.error(f"Error formatting context for {chat_id}: {e}")
            return ""

    def clear_context(self, chat_id: str) -> bool:
        try:
            return self.storage.clear_chat_history(chat_id)
        except Exception as e:
            logger.error(f"Error clearing context for {chat_id}: {e}")
            return False

    def get_last_user_message(self, chat_id: str) -> Optional[str]:
        try:
            messages = self.get_context(chat_id)
            for msg in reversed(messages):
                if msg.role == "user":
                    return msg.content
            return None
        except Exception as e:
            logger.error(f"Error getting last user message for {chat_id}: {e}")
            return None

    def should_use_database(self, message: str, context: str = "") -> bool:
        database_keywords = [
            "table", "database", "query", "select", "count", "sum", "average",
            "customers", "orders", "products", "sales", "records", "data",
            "show", "list", "find", "search", "how many", "what are", "which",
            "total", "recent", "last", "first", "latest", "oldest"
        ]
        
        combined_text = f"{message} {context}".lower()
        
        return any(keyword in combined_text for keyword in database_keywords)

context_manager = ContextManager()