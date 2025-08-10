from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from typing import List, Dict
import json

class CurriculumGenerator(BaseTool):
    name: str = "curriculum_generator"
    description: str = "Breaks down a topic into 3-5 subtopics suitable for a 5-minute educational video"
    llm: ChatOpenAI = None
    
    def __init__(self):
        super().__init__()
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.7
        )
    
    def _run(self, topic: str) -> List[Dict]:
        """
        Generate a curriculum structure for the given topic.
        
        Args:
            topic (str): The main topic to break down
            
        Returns:
            List[Dict]: List of subtopics with structure:
                {
                    "title": str,
                    "introduction": str,
                    "main_body": str,
                    "summary": str,
                    "estimated_duration": int  # in seconds
                }
        """
        
        prompt = f"""
        Break down the topic "{topic}" into 3-5 subtopics suitable for a 5-minute educational video.
        
        For each subtopic, provide:
        - title: A clear, concise title
        - introduction: A brief 1-2 sentence introduction
        - main_body: Key points and explanations (2-3 sentences)
        - summary: A 1-sentence summary
        - estimated_duration: Target 60-90 seconds per subtopic
        
        Return the result as a JSON array of objects with these exact field names.
        Ensure the total duration is approximately 5 minutes (300 seconds).
        
        Focus on making the content engaging and educational, suitable for a conversational video format.
        """
        
        try:
            response = self.llm.invoke(prompt)
            curriculum = json.loads(response.content)
            
            # Validate the structure
            if not isinstance(curriculum, list):
                raise ValueError("Response is not a list")
            
            for subtopic in curriculum:
                required_fields = ["title", "introduction", "main_body", "summary", "estimated_duration"]
                if not all(field in subtopic for field in required_fields):
                    raise ValueError(f"Missing required fields in subtopic: {subtopic}")
            
            return curriculum
            
        except json.JSONDecodeError:
            # Fallback: create a basic structure if JSON parsing fails
            return self._create_fallback_curriculum(topic)
        except Exception as e:
            print(f"Error generating curriculum: {e}")
            return self._create_fallback_curriculum(topic)
    
    def _create_fallback_curriculum(self, topic: str) -> List[Dict]:
        """Create a basic curriculum structure as fallback"""
        return [
            {
                "title": f"Introduction to {topic}",
                "introduction": f"Let's start by understanding what {topic} is and why it matters.",
                "main_body": f"We'll explore the fundamental concepts of {topic} and its basic principles.",
                "summary": f"This introduction gives us a solid foundation to build upon.",
                "estimated_duration": 60
            },
            {
                "title": f"Key Concepts of {topic}",
                "introduction": f"Now let's dive deeper into the main concepts of {topic}.",
                "main_body": f"We'll examine the core elements and how they work together.",
                "summary": f"These key concepts form the backbone of our understanding.",
                "estimated_duration": 90
            },
            {
                "title": f"Practical Applications",
                "introduction": f"Let's see how {topic} applies in real-world scenarios.",
                "main_body": f"We'll look at examples and practical uses of these concepts.",
                "summary": f"Understanding applications helps us see the value of this knowledge.",
                "estimated_duration": 90
            },
            {
                "title": f"Summary and Next Steps",
                "introduction": f"Let's wrap up what we've learned about {topic}.",
                "main_body": f"We'll review the key takeaways and suggest where to go from here.",
                "summary": f"This concludes our exploration of {topic}.",
                "estimated_duration": 60
            }
        ]
