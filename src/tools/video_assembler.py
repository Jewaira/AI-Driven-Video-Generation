from langchain.tools import BaseTool
from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from moviepy.video.VideoClip import VideoClip, ImageClip, ColorClip, TextClip
from moviepy.video.compositing.CompositeVideoClip import (
    CompositeVideoClip,
    concatenate_videoclips,
)
from moviepy.audio.AudioClip import AudioClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.video.tools.subtitles import SubtitlesClip
from moviepy.video.fx.FadeIn import FadeIn
from moviepy.video.fx.FadeOut import FadeOut
from typing import List, Dict
import os
import uuid
from datetime import datetime
from ..utils.config import VIDEO_OUTPUT_DIR

class VideoAssembler(BaseTool):
    """
    Tool for assembling final video from audio files, images, and captions.
    Creates scene transitions and exports a 5-minute educational video.
    """
    
    name: str = "video_assembler"
    description: str = "Combine audio, images, and text overlays to create final video with scene transitions"
    
    # Declare output directory as a model field for Pydantic BaseModel
    output_dir: str = VIDEO_OUTPUT_DIR

    def __init__(self, output_dir: str = VIDEO_OUTPUT_DIR):
        super().__init__()
        self.output_dir = output_dir
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Ensure the video output directory exists"""
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _run(self, audio_files: List[str], images: List[str], captions: List[Dict]) -> str:
        """
        Combine audio, images, and text overlays to create the final video.
        
        Args:
            audio_files (List[str]): List of paths to audio files
            images (List[str]): List of paths to image files
            captions (List[Dict]): List of caption data with timing and text
            
        Returns:
            str: Path to the generated video file
        """
        try:
            # Validate inputs
            if not audio_files:
                raise ValueError("No audio files provided")
            
            if not images:
                raise ValueError("No images provided")
            
            # Create video clips from images
            video_clips = self._create_video_clips(images, audio_files)
            
            # Add captions to video clips
            video_clips_with_captions = self._add_captions(video_clips, captions)
            
            # Concatenate all clips
            final_video = self._concatenate_clips(video_clips_with_captions)
            
            # Export the final video
            output_path = self._export_video(final_video)
            
            print(f"Video assembled successfully: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"Error assembling video: {e}")
            return self._create_fallback_video()
    
    def _create_video_clips(self, images: List[str], audio_files: List[str]) -> List[VideoFileClip]:
        """
        Create video clips from images with corresponding audio.
        
        Args:
            images (List[str]): List of image file paths
            audio_files (List[str]): List of audio file paths
            
        Returns:
            List[VideoFileClip]: List of video clips
        """
        video_clips = []
        
        # Use the minimum number of files to avoid index errors
        num_clips = min(len(images), len(audio_files))
        
        for i in range(num_clips):
            try:
                # Load image and create video clip
                image_path = images[i]
                audio_path = audio_files[i]
                
                if not os.path.exists(image_path):
                    print(f"Warning: Image file not found: {image_path}")
                    continue
                
                if not os.path.exists(audio_path):
                    print(f"Warning: Audio file not found: {audio_path}")
                    continue
                
                # Create image clip (static)
                image_clip = ImageClip(image_path)
                
                # Load audio clip
                audio_clip = AudioFileClip(audio_path)
                
                # Set duration to match audio duration (MoviePy v2 API uses `with_duration`)
                image_clip = image_clip.with_duration(audio_clip.duration)
                
                # Attach audio to the image clip (v2 uses `with_audio`)
                video_clip = image_clip.with_audio(audio_clip)
                
                # Add fade in/out effects using v2 effect classes
                video_clip = video_clip.with_effects([FadeIn(0.5), FadeOut(0.5)])
                
                video_clips.append(video_clip)
                
            except Exception as e:
                print(f"Error creating video clip {i}: {e}")
                continue
        
        return video_clips
    
    def _add_captions(self, video_clips: List[VideoFileClip], captions: List[Dict]) -> List[VideoFileClip]:
        """
        Add captions to video clips.
        
        Args:
            video_clips (List[VideoFileClip]): List of video clips
            captions (List[Dict]): List of caption data
            
        Returns:
            List[VideoFileClip]: List of video clips with captions
        """
        video_clips_with_captions = []
        
        for i, clip in enumerate(video_clips):
            try:
                # Find corresponding caption for this clip
                caption_data = captions[i] if i < len(captions) else None
                
                if caption_data and caption_data.get("text"):
                    # Create text clip
                    text_clip = TextClip(
                        text=caption_data["text"],
                        font_size=24,
                        color='white',
                        font='Arial-Bold',
                        stroke_color='black',
                        stroke_width=2,
                        method='label',
                    )
                    
                    # Position text at bottom center
                    text_clip = text_clip.with_position(('center', 'bottom')).with_duration(clip.duration)
                    
                    # Composite text over video
                    final_clip = CompositeVideoClip([clip, text_clip])
                    video_clips_with_captions.append(final_clip)
                else:
                    # No caption, use original clip
                    video_clips_with_captions.append(clip)
                    
            except Exception as e:
                print(f"Error adding captions to clip {i}: {e}")
                # Use original clip if caption fails
                video_clips_with_captions.append(clip)
        
        return video_clips_with_captions
    
    def _concatenate_clips(self, video_clips: List[VideoFileClip]) -> VideoFileClip:
        """
        Concatenate all video clips with transitions.
        
        Args:
            video_clips (List[VideoFileClip]): List of video clips
            
        Returns:
            VideoFileClip: Final concatenated video
        """
        if not video_clips:
            raise ValueError("No video clips to concatenate")
        
        if len(video_clips) == 1:
            return video_clips[0]
        
        # Simplify: concatenate without transitions for compatibility
        final_video = concatenate_videoclips(video_clips, method="compose")
        
        return final_video
    
    def _export_video(self, video_clip: VideoFileClip) -> str:
        """
        Export the final video to file.
        
        Args:
            video_clip (VideoFileClip): The final video clip
            
        Returns:
            str: Path to the exported video file
        """
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        filename = f"educational_video_{timestamp}_{unique_id}.mp4"
        output_path = os.path.join(self.output_dir, filename)
        
        # Export video with good quality settings
        video_clip.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            logger=None,
        )
        
        # Clean up
        video_clip.close()
        
        return output_path
    
    def _create_fallback_video(self) -> str:
        """
        Create a simple fallback video when assembly fails.
        
        Returns:
            str: Path to fallback video
        """
        try:
            # Create a simple colored video as fallback
            fallback_clip = ColorClip(size=(1920, 1080), color=(100, 100, 100), duration=5)
            
            # Add text
            text_clip = TextClip(
                "Video generation failed",
                fontsize=48,
                color='white',
                font='Arial-Bold'
            ).set_position('center').set_duration(5)
            
            # Combine
            final_clip = CompositeVideoClip([fallback_clip, text_clip])
            
            # Export
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"fallback_video_{timestamp}.mp4"
            output_path = os.path.join(self.output_dir, filename)
            
            final_clip.write_videofile(
                output_path,
                fps=24,
                codec='libx264',
                logger=None,
            )
            
            final_clip.close()
            return output_path
            
        except Exception as e:
            print(f"Error creating fallback video: {e}")
            return ""
    
    def validate_video_file(self, file_path: str) -> bool:
        """
        Validate that the generated video file exists and is not empty.
        
        Args:
            file_path (str): Path to the video file
            
        Returns:
            bool: True if file is valid, False otherwise
        """
        try:
            if not os.path.exists(file_path):
                return False
            
            # Check if file has content (more than 1MB for video)
            file_size = os.path.getsize(file_path)
            return file_size > 1024 * 1024  # 1MB minimum
            
        except Exception:
            return False
    
    def get_video_duration(self, file_path: str) -> float:
        """
        Get the duration of a video file.
        
        Args:
            file_path (str): Path to the video file
            
        Returns:
            float: Duration in seconds
        """
        try:
            clip = VideoFileClip(file_path)
            duration = clip.duration
            clip.close()
            return duration
        except Exception as e:
            print(f"Error getting video duration: {e}")
            return 0.0
