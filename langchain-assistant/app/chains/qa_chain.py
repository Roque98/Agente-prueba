import logging
import requests
import json
from typing import Dict, Any, List
from app.core.config import settings
from app.utils.prompts import QA_CHAIN_TEMPLATE, ROUTER_TEMPLATE

logger = logging.getLogger(__name__)

class QAChain:
    def __init__(self):
        # OpenAI API configuration
        self.api_key = settings.openai_api_key
        self.model = settings.openai_model
        self.temperature = settings.openai_temperature
        self.api_url = "https://api.openai.com/v1/chat/completions"
        
        # HTTP headers for requests
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        logger.info(f"QA Chain initialized with model: {self.model} (using HTTP requests)")

    def _create_messages(self, template: str, **kwargs) -> List[Dict[str, str]]:
        """Create messages for OpenAI API from template"""
        # Format the template with provided variables
        formatted_prompt = template.format(**kwargs)
        
        return [
            {
                "role": "system",
                "content": "You are a helpful AI assistant."
            },
            {
                "role": "user", 
                "content": formatted_prompt
            }
        ]
    
    def _make_openai_request(self, messages: List[Dict], temperature: float = None, max_tokens: int = 1000) -> Dict[str, Any]:
        """Make HTTP request to OpenAI API using requests library"""
        
        # Use instance temperature if not specified
        if temperature is None:
            temperature = self.temperature
        
        # Prepare request payload
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            logger.debug(f"Making HTTP request to OpenAI API: {json.dumps(payload, indent=2)}")
            
            # Make HTTP POST request
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30  # 30 seconds timeout
            )
            
            # Log response status
            logger.debug(f"HTTP Response Status: {response.status_code}")
            
            # Check for HTTP errors
            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"HTTP Error {response.status_code}: {error_detail}")
                raise Exception(f"OpenAI API HTTP Error {response.status_code}: {error_detail}")
            
            # Parse JSON response
            response_data = response.json()
            
            # Check for API errors in response
            if "error" in response_data:
                error_msg = response_data["error"].get("message", "Unknown API error")
                logger.error(f"OpenAI API Error: {error_msg}")
                raise Exception(f"OpenAI API Error: {error_msg}")
            
            return response_data
            
        except requests.exceptions.Timeout:
            logger.error("Request timeout to OpenAI API")
            raise Exception("Request timeout to OpenAI API")
        
        except requests.exceptions.ConnectionError:
            logger.error("Connection error to OpenAI API")
            raise Exception("Connection error to OpenAI API")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"HTTP Request error: {e}")
            raise Exception(f"HTTP Request error: {e}")
        
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            raise Exception(f"Invalid JSON response from OpenAI API")
        
        except Exception as e:
            logger.error(f"Unexpected error in OpenAI request: {e}")
            raise

    def answer_question(self, question: str, context: str = "") -> Dict[str, Any]:
        try:
            logger.info(f"Making HTTP request to OpenAI API with model: {self.model}")
            logger.info(f"Question: {question[:100]}...")
            
            # Create messages using the QA template
            messages = self._create_messages(
                QA_CHAIN_TEMPLATE,
                question=question,
                context=context
            )
            
            # Make HTTP request to OpenAI API
            response_data = self._make_openai_request(
                messages=messages,
                temperature=self.temperature,
                max_tokens=1000
            )
            
            # Extract response content from JSON
            answer = response_data["choices"][0]["message"]["content"].strip()
            
            # Extract usage information if available
            usage_info = response_data.get("usage", {})
            tokens_used = usage_info.get("total_tokens", 0)
            
            logger.info(f"Response received successfully. Tokens used: {tokens_used}")
            
            return {
                "response": answer,
                "success": True,
                "tokens_used": tokens_used,
                "prompt_tokens": usage_info.get("prompt_tokens", 0),
                "completion_tokens": usage_info.get("completion_tokens", 0)
            }
            
        except Exception as e:
            logger.error(f"Error in QA chain: {e}")
            return {
                "response": "I'm sorry, I encountered an error while processing your question.",
                "success": False,
                "error": str(e)
            }

    def route_question(self, question: str, context: str = "") -> str:
        try:
            logger.info(f"Routing question via HTTP request: {question[:100]}...")
            
            # Create messages using the router template
            messages = self._create_messages(
                ROUTER_TEMPLATE,
                question=question,
                context=context
            )
            
            # Make HTTP request for routing decision
            response_data = self._make_openai_request(
                messages=messages,
                temperature=0.1,  # Lower temperature for more consistent routing
                max_tokens=50
            )
            
            # Extract routing decision from JSON response
            result_text = response_data["choices"][0]["message"]["content"].strip().upper()
            logger.info(f"Routing decision from API: {result_text}")
            
            if "DATABASE" in result_text:
                return "DATABASE"
            elif "DIRECT" in result_text:
                return "DIRECT"
            else:
                # Fallback logic based on keywords
                database_indicators = [
                    "table", "database", "query", "select", "count", "records",
                    "customers", "orders", "products", "sales", "data",
                    "how many", "show me", "list", "find"
                ]
                
                question_lower = question.lower()
                if any(indicator in question_lower for indicator in database_indicators):
                    logger.info("Fallback routing: DATABASE (keyword match)")
                    return "DATABASE"
                else:
                    logger.info("Fallback routing: DIRECT")
                    return "DIRECT"
                    
        except Exception as e:
            logger.error(f"Error in routing: {e}")
            return "DIRECT"

qa_chain = QAChain()