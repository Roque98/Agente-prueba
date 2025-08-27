"""
Advanced LangChain 0.3 Examples
Demonstrates more sophisticated features like custom prompts, chains, and tools
"""
from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser, PydanticOutputParser
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from pydantic import BaseModel, Field
import json
from config import config

class TaskAnalysis(BaseModel):
    """Structured output for task analysis"""
    task_type: str = Field(description="Type of task (question, request, creative, etc.)")
    complexity: str = Field(description="Complexity level (simple, medium, complex)")
    suggested_approach: str = Field(description="Suggested approach to handle the task")
    confidence: float = Field(description="Confidence score (0.0 to 1.0)")

class AdvancedChatExamples:
    """
    Advanced examples showing LangChain 0.3 capabilities
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            api_key=config.OPENAI_API_KEY,
            model=config.OPENAI_MODEL,
            temperature=config.TEMPERATURE
        )
        self.parser = StrOutputParser()
    
    def structured_output_example(self, user_input: str) -> Dict[str, Any]:
        """
        Example using structured output with Pydantic models
        """
        # Create parser for structured output
        pydantic_parser = PydanticOutputParser(pydantic_object=TaskAnalysis)
        
        # Create prompt with format instructions
        prompt = ChatPromptTemplate.from_template(
            """Analyze the following user input and provide a structured analysis:

User Input: {input}

{format_instructions}

Provide your analysis based on the user input."""
        )
        
        # Create chain
        chain = (
            {"input": RunnablePassthrough(), "format_instructions": lambda x: pydantic_parser.get_format_instructions()}
            | prompt
            | self.llm
            | pydantic_parser
        )
        
        try:
            result = chain.invoke(user_input)
            return result.dict()
        except Exception as e:
            return {"error": f"Structured output failed: {str(e)}"}
    
    def multi_step_chain_example(self, topic: str) -> Dict[str, str]:
        """
        Example of a multi-step chain that processes information in stages
        """
        # Step 1: Generate ideas
        idea_prompt = ChatPromptTemplate.from_template(
            "Generate 3 key ideas about {topic}. Keep each idea to one sentence."
        )
        idea_chain = idea_prompt | self.llm | self.parser
        
        # Step 2: Expand on ideas
        expand_prompt = ChatPromptTemplate.from_template(
            "Take these ideas about {topic} and expand each one into a paragraph:\n\n{ideas}"
        )
        expand_chain = expand_prompt | self.llm | self.parser
        
        # Step 3: Create summary
        summary_prompt = ChatPromptTemplate.from_template(
            "Create a concise summary of this expanded content about {topic}:\n\n{expanded_content}"
        )
        summary_chain = summary_prompt | self.llm | self.parser
        
        try:
            # Execute the multi-step process
            ideas = idea_chain.invoke({"topic": topic})
            expanded = expand_chain.invoke({"topic": topic, "ideas": ideas})
            summary = summary_chain.invoke({"topic": topic, "expanded_content": expanded})
            
            return {
                "topic": topic,
                "ideas": ideas,
                "expanded_content": expanded,
                "summary": summary
            }
            
        except Exception as e:
            return {"error": f"Multi-step chain failed: {str(e)}"}
    
    def conditional_chain_example(self, user_input: str) -> str:
        """
        Example of conditional logic in chains
        """
        # Router to determine input type
        router_prompt = ChatPromptTemplate.from_template(
            """Classify the following input into one of these categories:
- question: If it's asking for information
- creative: If it's asking to create something
- analysis: If it's asking to analyze something
- other: If it doesn't fit the above

Input: {input}

Respond with only the category name (question, creative, analysis, or other)."""
        )
        
        # Different prompts for different types
        question_prompt = ChatPromptTemplate.from_template(
            "Answer this question clearly and concisely: {input}"
        )
        
        creative_prompt = ChatPromptTemplate.from_template(
            "Be creative and imaginative in responding to: {input}"
        )
        
        analysis_prompt = ChatPromptTemplate.from_template(
            "Provide a thorough analysis of: {input}"
        )
        
        default_prompt = ChatPromptTemplate.from_template(
            "Respond helpfully to: {input}"
        )
        
        def route_to_prompt(classification_result: str) -> ChatPromptTemplate:
            """Route to appropriate prompt based on classification"""
            classification = classification_result.strip().lower()
            
            if "question" in classification:
                return question_prompt
            elif "creative" in classification:
                return creative_prompt
            elif "analysis" in classification:
                return analysis_prompt
            else:
                return default_prompt
        
        try:
            # First, classify the input
            router_chain = router_prompt | self.llm | self.parser
            classification = router_chain.invoke({"input": user_input})
            
            # Then route to appropriate chain
            selected_prompt = route_to_prompt(classification)
            response_chain = selected_prompt | self.llm | self.parser
            response = response_chain.invoke({"input": user_input})
            
            return f"[Classified as: {classification}]\n\n{response}"
            
        except Exception as e:
            return f"Conditional chain failed: {str(e)}"
    
    def parallel_processing_example(self, topic: str) -> Dict[str, str]:
        """
        Example of parallel processing with multiple chains
        """
        # Define different analysis chains
        pros_prompt = ChatPromptTemplate.from_template(
            "List the main advantages or positive aspects of {topic}:"
        )
        cons_prompt = ChatPromptTemplate.from_template(
            "List the main disadvantages or potential issues with {topic}:"
        )
        facts_prompt = ChatPromptTemplate.from_template(
            "Provide key facts and statistics about {topic}:"
        )
        
        # Create individual chains
        pros_chain = pros_prompt | self.llm | self.parser
        cons_chain = cons_prompt | self.llm | self.parser
        facts_chain = facts_prompt | self.llm | self.parser
        
        try:
            # Execute chains in parallel (simulated - in real parallel execution you'd use async)
            pros = pros_chain.invoke({"topic": topic})
            cons = cons_chain.invoke({"topic": topic})
            facts = facts_chain.invoke({"topic": topic})
            
            return {
                "topic": topic,
                "pros": pros,
                "cons": cons,
                "facts": facts
            }
            
        except Exception as e:
            return {"error": f"Parallel processing failed: {str(e)}"}

def main():
    """
    Demonstrate advanced LangChain examples
    """
    print("🚀 LangChain 0.3 Advanced Examples")
    print("=" * 50)
    
    try:
        examples = AdvancedChatExamples()
        
        # Example 1: Structured Output
        print("\n📋 Example 1: Structured Output")
        user_input = "I need help creating a presentation about artificial intelligence"
        result = examples.structured_output_example(user_input)
        print(f"Input: {user_input}")
        print("Structured Analysis:")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        # Example 2: Multi-step Chain
        print("\n🔗 Example 2: Multi-step Chain")
        topic = "renewable energy"
        result = examples.multi_step_chain_example(topic)
        print(f"Topic: {topic}")
        for key, value in result.items():
            if key != "topic":
                print(f"\n{key.upper()}:")
                print(f"  {value}")
        
        # Example 3: Conditional Chain
        print("\n🛤️  Example 3: Conditional Chain")
        test_inputs = [
            "What is machine learning?",
            "Write a poem about the ocean",
            "Analyze the pros and cons of remote work"
        ]
        
        for test_input in test_inputs:
            print(f"\nInput: {test_input}")
            result = examples.conditional_chain_example(test_input)
            print(f"Response: {result[:200]}...")
        
        # Example 4: Parallel Processing
        print("\n⚡ Example 4: Parallel Processing")
        topic = "electric vehicles"
        result = examples.parallel_processing_example(topic)
        print(f"Topic: {topic}")
        for key, value in result.items():
            if key != "topic":
                print(f"\n{key.upper()}:")
                print(f"  {value[:150]}...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure to:")
        print("1. Copy .env.example to .env")
        print("2. Add your OpenAI API key to .env")
        print("3. Install requirements: pip install -r requirements.txt")

if __name__ == "__main__":
    main()