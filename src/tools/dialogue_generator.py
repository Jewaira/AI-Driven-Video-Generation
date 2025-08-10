from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from typing import List, Dict
import json

class DialogueGenerator(BaseTool):
    name: str = "dialogue_generator"
    description: str = "Generates conversational dialogue between characters for educational content"
    llm: ChatOpenAI = None
    
    def __init__(self):
        super().__init__()
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.8
        )
    
    def _run(self, subtopic: Dict, characters: List[Dict]) -> Dict:
        """
        Generate conversational dialogue between characters for a subtopic.
        
        Args:
            subtopic (Dict): The subtopic with title, introduction, main_body, summary
            characters (List[Dict]): List of character information
            
        Returns:
            Dict: Dialogue structure with scene_id and dialogues
                {
                    "scene_id": str,
                    "scene_description": str,
                    "dialogues": [
                        {
                            "character": str,
                            "text": str,
                            "duration": float  # estimated duration in seconds
                        }
                    ]
                }
        """
        
        # Extract character information
        character_names = [char["name"] for char in characters]
        character_descriptions = {char["name"]: char["visual_description"] for char in characters}
        
        prompt = f"""
        Generate a conversational dialogue between {', '.join(character_names)} for the educational subtopic: "{subtopic['title']}"
        
        Context:
        - Introduction: {subtopic['introduction']}
        - Main Body: {subtopic['main_body']}
        - Summary: {subtopic['summary']}
        
        Character Information:
        {json.dumps(character_descriptions, indent=2)}
        
        Requirements:
        1. Create a natural conversation that covers the educational content
        2. Each character should have a distinct personality and speaking style
        3. Include scene descriptions for visual context
        4. Estimate duration for each dialogue line (aim for 60-90 seconds total)
        5. Make it engaging and educational, not just a lecture
        
        Return the result as a JSON object with this exact structure:
        {{
            "scene_id": "scene_1",
            "scene_description": "Brief description of the visual setting",
            "dialogues": [
                {{
                    "character": "character_name",
                    "text": "The dialogue text",
                    "duration": 15.5
                }}
            ]
        }}
        
        Ensure the dialogue flows naturally and covers all the educational points from the subtopic.
        """
        
        try:
            response = self.llm.invoke(prompt)
            dialogue_data = json.loads(response.content)
            
            # Validate the structure
            required_fields = ["scene_id", "scene_description", "dialogues"]
            if not all(field in dialogue_data for field in required_fields):
                raise ValueError("Missing required fields in dialogue data")
            
            if not isinstance(dialogue_data["dialogues"], list):
                raise ValueError("Dialogues must be a list")
            
            for dialogue in dialogue_data["dialogues"]:
                dialogue_fields = ["character", "text", "duration"]
                if not all(field in dialogue for field in dialogue_fields):
                    raise ValueError(f"Missing required fields in dialogue: {dialogue}")
                
                # Validate character name
                if dialogue["character"] not in character_names:
                    raise ValueError(f"Invalid character name: {dialogue['character']}")
                
                # Validate duration
                if not isinstance(dialogue["duration"], (int, float)) or dialogue["duration"] <= 0:
                    raise ValueError(f"Invalid duration: {dialogue['duration']}")
            
            return dialogue_data
            
        except json.JSONDecodeError:
            # Fallback: create a basic dialogue structure
            return self._create_fallback_dialogue(subtopic, characters)
        except Exception as e:
            print(f"Error generating dialogue: {e}")
            return self._create_fallback_dialogue(subtopic, characters)
    
    def _create_fallback_dialogue(self, subtopic: Dict, characters: List[Dict]) -> Dict:
        """Create a basic dialogue structure as fallback"""
        character_names = [char["name"] for char in characters]
        
        return {
            "scene_id": f"scene_{subtopic['title'].lower().replace(' ', '_')}",
            "scene_description": f"Educational setting with {', '.join(character_names)} discussing {subtopic['title']}",
            "dialogues": [
                {
                    "character": character_names[0],
                    "text": subtopic["introduction"],
                    "duration": 20.0
                },
                {
                    "character": character_names[1] if len(character_names) > 1 else character_names[0],
                    "text": subtopic["main_body"],
                    "duration": 40.0
                },
                {
                    "character": character_names[0],
                    "text": subtopic["summary"],
                    "duration": 15.0
                }
            ]
        }
