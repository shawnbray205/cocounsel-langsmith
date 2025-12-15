"""
Example usage of CoCounsel Legal Research Agent.

This script demonstrates basic usage, advanced features, and monitoring.
"""

import os
from dotenv import load_dotenv
from cocounsel import CoCounselAgent

# Load environment variables
load_dotenv()

def basic_example():
    """Basic research example."""
    print("=" * 60)
    print("BASIC EXAMPLE: Simple Contract Query")
    print("=" * 60)
    
    # Initialize agent
    agent = CoCounselAgent(
        max_retries=2,
        quality_threshold=75,
        langsmith_project="cocounsel-demo"
    )
    
    # Run research
    result = agent.research(
        query="What are the remedies for material breach of contract?",
        jurisdiction="federal",
        practice_area="contract",
        user_id="demo_user"
    )
    
    # Print results
    print(f"\nSession ID: {result.session_id}")
    print(f"Quality Score: {result.quality_report.quality_score}/100")
    print(f"Retry Count: {result.retry_count}")
    print(f"Cases Analyzed: {result.metadata['cases_analyzed']}")
    print(f"\nExecutive Summary:")
    print(result.synthesis.executive_summary)
    print(f"\n{'-' * 60}\n")
    print("Memorandum Preview (first 500 chars):")
    print(result.memorandum[:500] + "...")
    

def followup_example():
    """Follow-up query example."""
    print("\n" + "=" * 60)
    print("FOLLOW-UP EXAMPLE: Multi-turn Conversation")
    print("=" * 60)
    
    agent = CoCounselAgent(langsmith_project="cocounsel-demo")
    
    # Initial query
    print("\n[Query 1]: Initial research")
    result1 = agent.research(
        query="What are the elements of breach of contract?",
        jurisdiction="federal",
        practice_area="contract",
        user_id="demo_user"
    )
    
    print(f"Session 1 ID: {result1.session_id}")
    print(f"Quality Score: {result1.quality_report.quality_score}")
    
    # Follow-up query
    print("\n[Query 2]: Follow-up question")
    result2 = agent.research(
        query="What about specific performance as a remedy?",
        jurisdiction="federal",
        practice_area="contract",
        user_id="demo_user",
        is_followup=True,
        previous_session_id=result1.session_id
    )
    
    print(f"Session 2 ID: {result2.session_id}")
    print(f"Quality Score: {result2.quality_report.quality_score}")
    print(f"References previous session: {result2.metadata.get('referenced_previous', False)}")


def advanced_example():
    """Advanced usage with custom configuration."""
    print("\n" + "=" * 60)
    print("ADVANCED EXAMPLE: Complex Query with Custom Settings")
    print("=" * 60)
    
    agent = CoCounselAgent(
        max_retries=3,  # More retries for complex queries
        quality_threshold=85,  # Higher quality threshold
        langsmith_project="cocounsel-advanced"
    )
    
    result = agent.research(
        query="""
        Can an employer enforce a non-compete agreement against 
        a former employee who was terminated without cause? 
        Consider enforceability in California.
        """,
        jurisdiction="california",
        practice_area="employment",
        user_id="demo_user",
        output_format="opinion_letter"
    )
    
    print(f"\nQuality Metrics:")
    print(f"  Overall Score: {result.quality_report.quality_score}/100")
    print(f"  Legal Accuracy: {result.quality_report.metrics.get('legalAccuracy', 'N/A')}")
    print(f"  Citation Quality: {result.quality_report.metrics.get('citationQuality', 'N/A')}")
    print(f"  Reasoning Depth: {result.quality_report.metrics.get('reasoningDepth', 'N/A')}")
    
    print(f"\nSynthesis Metrics:")
    print(f"  Precedents Cited: {result.synthesis.quality_metrics.precedent_count}")
    print(f"  Authority Level: {result.synthesis.quality_metrics.authority_level}")
    print(f"  Analysis Depth: {result.synthesis.quality_metrics.analysis_depth}")
    
    if result.quality_report.needs_expert_review:
        print("\n⚠️  This result has been flagged for expert review")
        print(f"Issues: {', '.join(result.quality_report.issues)}")


def error_handling_example():
    """Demonstrate error handling and retry logic."""
    print("\n" + "=" * 60)
    print("ERROR HANDLING: Vague Query (May Trigger Retry)")
    print("=" * 60)
    
    agent = CoCounselAgent(langsmith_project="cocounsel-demo")
    
    try:
        # Intentionally vague query that may need retry
        result = agent.research(
            query="contract",  # Very vague
            jurisdiction="federal",
            practice_area="contract",
            user_id="demo_user"
        )
        
        if result.retry_count > 0:
            print(f"\n✓ Query required {result.retry_count} retries")
            print(f"Final Quality Score: {result.quality_report.quality_score}")
            print("System successfully improved analysis through retry logic")
        else:
            print("\n✓ Query succeeded on first attempt")
            
    except Exception as e:
        print(f"\n✗ Error occurred: {str(e)}")
        print("This demonstrates the importance of clear, specific queries")


def monitoring_example():
    """Show monitoring and observability features."""
    print("\n" + "=" * 60)
    print("MONITORING: LangSmith Tracing Example")
    print("=" * 60)
    
    # Enable detailed tracing
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    
    agent = CoCounselAgent(langsmith_project="cocounsel-monitoring")
    
    result = agent.research(
        query="What is the statute of limitations for breach of contract?",
        jurisdiction="new_york",
        practice_area="contract",
        user_id="demo_user"
    )
    
    print("\n✓ Research completed with full tracing")
    print(f"Duration: {result.metadata['duration']:.2f} seconds")
    print(f"Stages completed: {len(result.metadata.get('stages', []))}")
    print("\nView detailed trace at: https://smith.langchain.com")
    print(f"Project: cocounsel-monitoring")
    print(f"Session ID: {result.session_id}")


if __name__ == "__main__":
    # Check for required environment variables
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not set")
        print("Please set your API key in .env file")
        exit(1)
    
    print("\nCoCounsel Legal Research Agent - Example Usage\n")
    
    try:
        # Run examples
        basic_example()
        followup_example()
        advanced_example()
        error_handling_example()
        monitoring_example()
        
        print("\n" + "=" * 60)
        print("All examples completed successfully!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except Exception as e:
        print(f"\n\nError running examples: {str(e)}")
        raise
