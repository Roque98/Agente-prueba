import logging
from typing import Optional, Dict, Any
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.core.database import db_manager
from app.utils.validators import SQLValidator
from app.utils.prompts import SQL_AGENT_PREFIX

logger = logging.getLogger(__name__)

class SQLChain:
    def __init__(self):
        self._agent = None
        self._db = None
        self._setup_agent()

    def _setup_agent(self):
        try:
            self._db = SQLDatabase.from_uri(db_manager.get_connection_string())
            
            llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                temperature=settings.openai_temperature
            )
            
            self._agent = create_sql_agent(
                llm=llm,
                db=self._db,
                agent_type="openai-tools",
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=3
            )
            
            logger.info("SQL agent initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize SQL agent: {e}")
            self._agent = None

    def _get_table_info(self) -> str:
        try:
            return db_manager.get_table_info()
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return "Table information not available"

    def execute_query(self, question: str, context: str = "") -> Dict[str, Any]:
        if not self._agent:
            return {
                "response": "SQL agent is not available. Please check database connection.",
                "success": False,
                "error": "Agent not initialized"
            }

        try:
            table_info = self._get_table_info()
            
            enhanced_prompt = SQL_AGENT_PREFIX.format(
                table_info=table_info,
                context=context
            )
            
            full_question = f"{enhanced_prompt}\n\nUser question: {question}"
            
            result = self._agent.invoke({"input": full_question})
            
            # Extract the output from agent response
            result_output = result.get("output", str(result)) if isinstance(result, dict) else str(result)
            
            executed_query = self._extract_query_from_result(result_output)
            
            if executed_query:
                is_safe, safety_message = SQLValidator.is_safe_query(executed_query)
                if not is_safe:
                    return {
                        "response": f"Query validation failed: {safety_message}",
                        "success": False,
                        "error": "Unsafe query detected",
                        "query_executed": executed_query
                    }

            return {
                "response": result_output,
                "success": True,
                "query_executed": executed_query
            }

        except Exception as e:
            logger.error(f"Error executing SQL query: {e}")
            return {
                "response": f"I encountered an error while processing your request: {str(e)}",
                "success": False,
                "error": str(e)
            }

    def _extract_query_from_result(self, result: str) -> Optional[str]:
        try:
            import re
            
            sql_patterns = [
                r'```sql\s*(.*?)\s*```',
                r'SQL:\s*(SELECT.*?)(?:\n|$)',
                r'(SELECT\s+.*?)(?:\n\n|$)',
            ]
            
            for pattern in sql_patterns:
                match = re.search(pattern, result, re.DOTALL | re.IGNORECASE)
                if match:
                    query = match.group(1).strip()
                    if query and query.upper().startswith('SELECT'):
                        return SQLValidator.sanitize_query(query)
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting query from result: {e}")
            return None

    def test_connection(self) -> bool:
        try:
            if not self._db:
                return False
            
            test_result = self._db.run("SELECT 1 as test")
            return "1" in str(test_result)
            
        except Exception as e:
            logger.error(f"SQL connection test failed: {e}")
            return False

sql_chain = SQLChain()