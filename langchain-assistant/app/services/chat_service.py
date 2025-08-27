import logging
from typing import Dict, Any
from app.services.context_manager import context_manager
from app.services.sql_agent import sql_agent
from app.chains.qa_chain import qa_chain
from app.utils.validators import InputValidator
from app.models.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self):
        self.context_manager = context_manager
        self.sql_agent = sql_agent
        self.qa_chain = qa_chain

    async def process_message(self, chat_request: ChatRequest) -> ChatResponse:
        try:
            chat_id = chat_request.chat_id
            message = chat_request.message
            
            is_valid, validation_message = InputValidator.validate_message(message)
            if not is_valid:
                return ChatResponse(
                    response=f"Invalid input: {validation_message}",
                    success=False,
                    error=validation_message
                )
            
            sanitized_message = InputValidator.sanitize_input(message)
            
            context = self.context_manager.format_context_for_llm(chat_id)
            
            # Temporarily disable routing to save API calls - always use direct query
            # route = self.qa_chain.route_question(sanitized_message, context)
            
            # if route == "DATABASE":
            #     result = await self._handle_database_query(sanitized_message, context)
            #     query_executed = result.get("query_executed")
            # else:
            result = await self._handle_direct_query(sanitized_message, context)
            query_executed = None
            
            self.context_manager.add_message(chat_id, "user", sanitized_message)
            self.context_manager.add_message(
                chat_id, 
                "assistant", 
                result["response"], 
                query_executed
            )
            
            return ChatResponse(
                response=result["response"],
                query_executed=query_executed,
                success=result["success"],
                error=result.get("error")
            )
            
        except Exception as e:
            logger.error(f"Error in chat service: {e}")
            return ChatResponse(
                response="I'm sorry, I encountered an unexpected error. Please try again.",
                success=False,
                error=str(e)
            )

    async def _handle_database_query(self, message: str, context: str) -> Dict[str, Any]:
        try:
            if not self.sql_agent.test_connection():
                return {
                    "response": "I'm unable to connect to the database right now. Please try again later.",
                    "success": False,
                    "error": "Database connection failed"
                }
            
            result = self.sql_agent.process_query(message, context)
            
            if not result["success"]:
                fallback_response = await self._handle_direct_query(message, context)
                fallback_response["response"] = (
                    f"I couldn't query the database for that information. "
                    f"Here's what I can tell you: {fallback_response['response']}"
                )
                return fallback_response
            
            return result
            
        except Exception as e:
            logger.error(f"Error handling database query: {e}")
            return {
                "response": "I encountered an error while querying the database.",
                "success": False,
                "error": str(e)
            }

    async def _handle_direct_query(self, message: str, context: str) -> Dict[str, Any]:
        try:
            result = self.qa_chain.answer_question(message, context)
            return result
            
        except Exception as e:
            logger.error(f"Error handling direct query: {e}")
            return {
                "response": "I'm sorry, I couldn't process your question right now.",
                "success": False,
                "error": str(e)
            }

    def get_chat_history(self, chat_id: str) -> Dict[str, Any]:
        try:
            is_valid, validation_message = InputValidator.validate_chat_id(chat_id)
            if not is_valid:
                return {
                    "error": f"Invalid chat ID: {validation_message}",
                    "success": False
                }
            
            messages = self.context_manager.get_context(chat_id)
            
            return {
                "chat_id": chat_id,
                "messages": [msg.model_dump() for msg in messages],
                "total_messages": len(messages),
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error getting chat history: {e}")
            return {
                "error": str(e),
                "success": False
            }

    def clear_chat_history(self, chat_id: str) -> Dict[str, Any]:
        try:
            is_valid, validation_message = InputValidator.validate_chat_id(chat_id)
            if not is_valid:
                return {
                    "error": f"Invalid chat ID: {validation_message}",
                    "success": False
                }
            
            success = self.context_manager.clear_context(chat_id)
            
            if success:
                return {
                    "message": f"Chat history cleared for {chat_id}",
                    "success": True
                }
            else:
                return {
                    "error": "Failed to clear chat history",
                    "success": False
                }
                
        except Exception as e:
            logger.error(f"Error clearing chat history: {e}")
            return {
                "error": str(e),
                "success": False
            }

    def health_check(self) -> Dict[str, Any]:
        try:
            database_connected = self.sql_agent.test_connection()
            redis_connected = self.context_manager.redis_client.is_connected()
            
            return {
                "status": "healthy" if database_connected and redis_connected else "degraded",
                "database_connected": database_connected,
                "redis_connected": redis_connected,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error in health check: {e}")
            return {
                "status": "unhealthy",
                "database_connected": False,
                "redis_connected": False,
                "error": str(e),
                "success": False
            }

chat_service = ChatService()