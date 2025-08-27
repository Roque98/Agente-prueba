import logging
from typing import Dict, Any, Optional
from app.chains.sql_chain import sql_chain
from app.utils.validators import SQLValidator

logger = logging.getLogger(__name__)

class SQLAgent:
    def __init__(self):
        self.sql_chain = sql_chain

    def process_query(self, question: str, context: str = "") -> Dict[str, Any]:
        try:
            logger.info(f"Processing SQL query: {question[:100]}...")
            
            result = self.sql_chain.execute_query(question, context)
            
            if result["success"]:
                logger.info("SQL query executed successfully")
                response = self._format_response(
                    result["response"], 
                    result.get("query_executed")
                )
                result["response"] = response
            else:
                logger.warning(f"SQL query failed: {result.get('error', 'Unknown error')}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in SQL agent: {e}")
            return {
                "response": "I encountered an error while querying the database. Please try rephrasing your question.",
                "success": False,
                "error": str(e)
            }

    def _format_response(self, raw_response: str, executed_query: Optional[str] = None) -> str:
        try:
            if "no rows" in raw_response.lower() or "empty" in raw_response.lower():
                return "I couldn't find any data matching your request. The query returned no results."
            
            if "error" in raw_response.lower():
                return "I encountered an issue while querying the database. Please try rephrasing your question."
            
            formatted_response = raw_response
            
            if executed_query and len(formatted_response) > 500:
                formatted_response = formatted_response[:500] + "..."
            
            return formatted_response
            
        except Exception as e:
            logger.error(f"Error formatting response: {e}")
            return raw_response

    def validate_and_sanitize_query(self, query: str) -> tuple[bool, str, str]:
        try:
            sanitized_query = SQLValidator.sanitize_query(query)
            is_safe, message = SQLValidator.is_safe_query(sanitized_query)
            return is_safe, message, sanitized_query
            
        except Exception as e:
            logger.error(f"Error validating query: {e}")
            return False, f"Validation error: {str(e)}", query

    def test_connection(self) -> bool:
        return self.sql_chain.test_connection()

sql_agent = SQLAgent()