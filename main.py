from src.agents.video_agent import create_video_agent
from src.utils.config import OPENAI_API_KEY  # ensures .env is loaded via load_dotenv
from dotenv import load_dotenv

load_dotenv()

def main():
    """Main execution script for the AI-driven video generation system."""
    try:
        if not OPENAI_API_KEY:
            print("Warning: OPENAI_API_KEY is not set. Some features may not work.")
        
        # Initialize agent
        print(" Initializing AI Video Generation System")
        print("="*50)
        agent = create_video_agent()
        
        # Get user input
        topic = input("Enter the topic for video generation: ")
        
        if not topic.strip():
            print("Error: Topic cannot be empty.")
            return
        
        print(f"\n Generating video for topic: {topic}")
        print(" This process includes:")
        print("   • Curriculum generation")
        print("   • Dialogue creation")
        print("   • Audio synthesis")
        print("   • Image generation")
        print("   • Video assembly")
        print("   • Quality assurance checks")
        print("\n  This may take a few minutes...")
        print("="*50)
        
        # Execute agent workflow
        initial_state = {"topic": topic}
        result = agent.invoke(initial_state)
        
        # Display final results
        print(f"\n Video Generation Complete!")
        print(f" Output file: {result['final_video']}")
        
        # Display QA summary if available
        if 'qa_results' in result and result['qa_results']:
            qa_results = result['qa_results']
            if isinstance(qa_results, dict) and 'overall_valid' in qa_results:
                if qa_results['overall_valid']:
                    print(" All quality checks passed!")
                else:
                    print("  Some quality issues detected. Please review the QA results above.")
        
        print("\n Your AI-generated video is ready!")
        
    except Exception as e:
        print(f" Error during video generation: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
