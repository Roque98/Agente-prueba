"""
Basic LangChain 0.3 ChatGPT Implementation
Simple example showing the core functionality of LangChain with OpenAI
"""
from typing import Dict, List, Any
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from config import config

class BasicChatBot:
    """
    A simple chatbot using LangChain 0.3 and OpenAI ChatGPT
    """
    
    def __init__(self):
        """Initialize the chatbot with OpenAI model"""
        try:
            config.validate()
        except ValueError as e:
            print(f"Configuration error: {e}")
            raise
        
        # Debug: Verificar que la API key sea la correcta
        print(f"Using API key: {config.OPENAI_API_KEY[:10]}...")

        # Initialize the LLM
        self.llm = ChatOpenAI(
            api_key=config.OPENAI_API_KEY,
            model=config.OPENAI_MODEL,
            temperature=config.TEMPERATURE
        )
        
        # Initialize output parser
        self.parser = StrOutputParser()
        
        # Create a simple prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content="You are a helpful AI assistant."),
            MessagesPlaceholder(variable_name="messages"),
            ("human", "{input}")
        ])
        
        # Create the chain using LangChain 0.3 syntax
        self.chain = self.prompt | self.llm | self.parser
        
        # Store conversation history
        self.conversation_history: List[Any] = []
        
        print(f"✅ ChatBot initialized with model: {self.llm.model_name}")
    
    def chat(self, user_input: str) -> str:
        """
        Process user input and return AI response
        
        Args:
            user_input (str): The user's message
            
        Returns:
            str: AI response
        """
        try:
            # Invoke the chain with current input and history
            response = self.chain.invoke({
                "input": user_input,
                "messages": self.conversation_history
            })
            
            # Update conversation history
            self.conversation_history.append(HumanMessage(content=user_input))
            self.conversation_history.append(AIMessage(content=response))
            
            # Keep only last 10 messages to avoid token limits
            if len(self.conversation_history) > 10:
                self.conversation_history = self.conversation_history[-10:]
            
            return response
            
        except Exception as e:
            error_msg = f"Error processing your request: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
    
    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []
        print("🔄 Conversation history reset")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary of current conversation"""
        return {
            "model": self.llm.model_name,
            "temperature": config.TEMPERATURE,
            "message_count": len(self.conversation_history),
            "last_messages": [
                {"role": "human" if isinstance(msg, HumanMessage) else "ai", 
                 "content": msg.content[:100] + "..." if len(msg.content) > 100 else msg.content}
                for msg in self.conversation_history[-4:]  # Last 4 messages
            ]
        }

class SimplePromptExample:
    """
    Example of simple prompt without conversation history
    """
    
    def __init__(self):
        # Debug: Verificar que la API key sea la correcta
        print(f"Using API key: {config.OPENAI_API_KEY[:10]}...")
        
        self.llm = ChatOpenAI(
            api_key=config.OPENAI_API_KEY,
            model=config.OPENAI_MODEL,
            temperature=config.TEMPERATURE
        )
        self.parser = StrOutputParser()
    
    def ask_question(self, question: str, system_prompt: str = "You are a helpful assistant.") -> str:
        """
        Ask a single question without maintaining conversation history
        
        Args:
            question (str): The question to ask
            system_prompt (str): System prompt to set AI behavior
            
        Returns:
            str: AI response
        """
        try:
            # Create a simple prompt template
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "{question}")
            ])
            
            # Create and invoke the chain
            chain = prompt | self.llm | self.parser
            response = chain.invoke({"question": question})
            
            return response
            
        except Exception as e:
            return f"Error: {str(e)}"

def main():
    """
    Example usage of the BasicChatBot
    """
    print("🤖 LangChain 0.3 Basic ChatGPT Example")
    print("=" * 50)
    
    try:
        # Example 1: Simple prompt
        print("\n📝 Example 1: Simple Question")
        simple_bot = SimplePromptExample()
        response = simple_bot.ask_question("What is the capital of France?")
        print(f"Q: What is the capital of France?")
        print(f"A: {response}")
        
        # Example 2: Conversational chatbot
        print(f"\n💬 Example 2: Conversational Chat")
        chatbot = BasicChatBot()
        
        # Simulate a conversation
        questions = [
            "Hello! What's your name?",
            "Can you help me with Python programming?",
            "What did I just ask you about?",  # Tests conversation memory
        ]
        
        for i, question in enumerate(questions, 1):
            print(f"\n👤 User: {question}")
            response = chatbot.chat(question)
            print(f"🤖 Bot: {response}")
        
        # Show conversation summary
        print(f"\n📊 Conversation Summary:")
        summary = chatbot.get_conversation_summary()
        for key, value in summary.items():
            if key == "last_messages":
                print(f"  {key}:")
                for msg in value:
                    print(f"    {msg['role']}: {msg['content']}")
            else:
                print(f"  {key}: {value}")
                
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure to:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to .env")
        print("3. Install requirements: pip install -r requirements.txt")

if __name__ == "__main__":
    main()