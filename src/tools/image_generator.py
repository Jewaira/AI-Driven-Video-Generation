from langchain.tools import BaseTool
from openai import OpenAI
import os
from typing import Dict, List
import base64
import requests
from PIL import Image
import io
import uuid
from datetime import datetime
from ..utils.config import IMAGE_OUTPUT_DIR, OPENAI_API_KEY
from pydantic import PrivateAttr

class ImageGenerator(BaseTool):
    """
    Tool for generating images using DALL-E based on scene descriptions and character information.
    Generates scene backgrounds and character avatars for video content.
    """
    
    name: str = "image_generator"
    description: str = "Generate images for video scenes using DALL-E based on scene descriptions and character information"
    
    # Declare attributes so Pydantic BaseModel allows them
    output_dir: str = IMAGE_OUTPUT_DIR
    _client: OpenAI = PrivateAttr(default_factory=lambda: OpenAI(api_key=OPENAI_API_KEY))

    def __init__(self):
        super().__init__()
        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _run(self, scene_description: str, character_info: Dict) -> str:
        """
        Generate an image based on scene description and character information.
        
        Args:
            scene_description (str): Description of the scene to generate
            character_info (Dict): Information about characters in the scene
            
        Returns:
            str: Path to the generated image file
        """
        try:
            # Create a detailed prompt combining scene description and character info
            prompt = self._create_image_prompt(scene_description, character_info)
            
            # Generate image using DALL-E
            response = self._client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1792x1024",
                quality="standard",
                response_format="b64_json",
                n=1
            )

            # Decode base64 and save locally (avoids external blob URL)
            image_b64 = response.data[0].b64_json
            image_bytes = base64.b64decode(image_b64)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"scene_{timestamp}_{unique_id}.png"
            filepath = os.path.join(self.output_dir, filename)

            with open(filepath, "wb") as f:
                f.write(image_bytes)

            print(f"Image saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error generating image: {e}")
            # Return a placeholder or default image path
            return self._get_placeholder_image()
    
    def _create_image_prompt(self, scene_description: str, character_info: Dict) -> str:
        """
        Create a detailed prompt for DALL-E based on scene description and character information.
        
        Args:
            scene_description (str): Description of the scene
            character_info (Dict): Character information
            
        Returns:
            str: Formatted prompt for image generation
        """
        # Extract character details
        character_name = character_info.get("name", "Character")
        visual_description = character_info.get("visual_description", "")
        gender = character_info.get("gender", "")
        
        # Create a comprehensive prompt
        prompt = f"""
        Create a professional educational video scene with the following elements:
        
        Scene: {scene_description}
        
        Character: {character_name} ({gender})
        Character appearance: {visual_description}
        
        Style requirements:
        - Clean, modern, professional look
        - Suitable for educational content
        - High contrast and clear visibility
        - Neutral background that doesn't distract from content
        - Character should be clearly visible and well-lit
        - Professional attire and posture
        
        The image should be suitable for use in an educational video with text overlays.
        """
        
        return prompt.strip()
    
    def _download_and_save_image(self, image_url: str) -> str:
        """
        Download image from URL and save to local directory.
        
        Args:
            image_url (str): URL of the image to download
            
        Returns:
            str: Path to the saved image file
        """
        try:
            # Download the image
            response = requests.get(image_url)
            response.raise_for_status()
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"scene_{timestamp}_{unique_id}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            # Save the image
            with open(filepath, "wb") as f:
                f.write(response.content)
            
            print(f"Image saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error downloading image: {e}")
            return self._get_placeholder_image()
    
    def _get_placeholder_image(self) -> str:
        """
        Create or return a placeholder image when generation fails.
        
        Returns:
            str: Path to placeholder image
        """
        placeholder_path = os.path.join(self.output_dir, "placeholder.png")
        
        # Create a simple placeholder image if it doesn't exist
        if not os.path.exists(placeholder_path):
            try:
                # Create a simple colored rectangle as placeholder
                img = Image.new('RGB', (1024, 1024), color='lightgray')
                img.save(placeholder_path)
                print(f"Created placeholder image: {placeholder_path}")
            except Exception as e:
                print(f"Error creating placeholder: {e}")
                return ""
        
        return placeholder_path
    
    def generate_character_avatar(self, character_info: Dict) -> str:
        """
        Generate a character avatar based on character information.
        
        Args:
            character_info (Dict): Character information including name, gender, visual_description
            
        Returns:
            str: Path to the generated character avatar
        """
        try:
            name = character_info.get("name", "Character")
            gender = character_info.get("gender", "")
            visual_description = character_info.get("visual_description", "")
            
            prompt = f"""
            Create a professional headshot/avatar of {name} ({gender}) with the following characteristics:
            {visual_description}
            
            Style requirements:
            - Professional headshot style
            - Clean background
            - Professional attire
            - Friendly, approachable expression
            - High quality, suitable for educational content
            - Square aspect ratio, centered composition
            """
            
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt.strip(),
                size="1024x1024",
                quality="standard",
                n=1
            )
            
            image_url = response.data[0].url
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"avatar_{name.lower()}_{timestamp}_{unique_id}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            # Download and save
            img_response = requests.get(image_url)
            img_response.raise_for_status()
            
            with open(filepath, "wb") as f:
                f.write(img_response.content)
            
            print(f"Character avatar saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error generating character avatar: {e}")
            return self._get_placeholder_image()
    
    def generate_scene_background(self, scene_description: str, style: str = "professional") -> str:
        """
        Generate a background image for a scene.
        
        Args:
            scene_description (str): Description of the scene
            style (str): Style of the background (professional, casual, etc.)
            
        Returns:
            str: Path to the generated background image
        """
        try:
            prompt = f"""
            Create a {style} background scene for: {scene_description}
            
            Style requirements:
            - Clean, uncluttered background
            - Professional appearance
            - Suitable for educational content
            - Good contrast for text overlays
            - Modern, clean aesthetic
            - Neutral colors that won't distract from content
            """
            
            response = self.client.images.generate(
                model="dall-e-3",
                prompt=prompt.strip(),
                size="1024x1024",
                quality="standard",
                n=1
            )
            
            image_url = response.data[0].url
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"background_{timestamp}_{unique_id}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            # Download and save
            img_response = requests.get(image_url)
            img_response.raise_for_status()
            
            with open(filepath, "wb") as f:
                f.write(img_response.content)
            
            print(f"Background image saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error generating background: {e}")
            return self._get_placeholder_image()
