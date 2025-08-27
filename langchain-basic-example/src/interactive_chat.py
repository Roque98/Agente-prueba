#!/usr/bin/env python3
"""
Interactive Chat Interface
Simple command-line interface for chatting with the LangChain ChatGPT bot
"""
import sys
from basic_chat import BasicChatBot
from advanced_examples import AdvancedChatExamples

def print_help():
    """Print help information"""
    print("\n📖 Available Commands:")
    print("  /help       - Show this help message")
    print("  /reset      - Reset conversation history")
    print("  /summary    - Show conversation summary")
    print("  /examples   - Run advanced examples")
    print("  /quit       - Exit the chat")
    print("  /exit       - Exit the chat")
    print("\nSimply type your message to chat with the AI!")

def run_advanced_examples():
    """Run a selection of advanced examples"""
    print("\n🚀 Running Advanced Examples...")
    
    try:
        examples = AdvancedChatExamples()
        
        # Quick structured output example
        print("\n📋 Structured Output Example:")
        result = examples.structured_output_example("Help me plan a weekend trip")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        # Quick conditional chain example
        print("\n🛤️  Conditional Chain Example:")
        result = examples.conditional_chain_example("What are the benefits of exercise?")
        print(f"  {result[:200]}...")
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")

def main():
    """
    Main interactive chat loop
    """
    print("🤖 LangChain 0.3 Interactive Chat")
    print("=" * 50)
    print("Type '/help' for commands or start chatting!")
    
    try:
        # Initialize chatbot
        chatbot = BasicChatBot()
        
        print("\n💬 Chat started! Type your message...")
        
        while True:
            try:
                # Get user input
                user_input = input("\n👤 You: ").strip()
                
                # Handle empty input
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.startswith('/'):
                    command = user_input.lower()
                    
                    if command in ['/quit', '/exit']:
                        print("👋 Goodbye!")
                        break
                    
                    elif command == '/help':
                        print_help()
                    
                    elif command == '/reset':
                        chatbot.reset_conversation()
                    
                    elif command == '/summary':
                        summary = chatbot.get_conversation_summary()
                        print(f"\n📊 Conversation Summary:")
                        for key, value in summary.items():
                            if key == "last_messages":
                                print(f"  {key}:")
                                for msg in value:
                                    print(f"    {msg['role']}: {msg['content']}")
                            else:
                                print(f"  {key}: {value}")
                    
                    elif command == '/examples':
                        run_advanced_examples()
                    
                    else:
                        print(f"❓ Unknown command: {user_input}")
                        print("Type '/help' for available commands")
                    
                    continue
                
                # Process regular chat message
                print("🤖 Bot: ", end="", flush=True)
                response = chatbot.chat(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat interrupted. Goodbye!")
                break
            
            except EOFError:
                print("\n\n👋 Chat ended. Goodbye!")
                break
            
            except Exception as e:
                print(f"❌ Error: {e}")
                print("Type '/help' for commands or continue chatting...")
    
    except Exception as e:
        print(f"❌ Failed to initialize chatbot: {e}")
        print("\nMake sure to:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to .env")
        print("3. Install requirements: pip install -r requirements.txt")
        sys.exit(1)

if __name__ == "__main__":
    main()