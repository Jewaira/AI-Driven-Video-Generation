import os
from typing import List, Dict, Optional
import moviepy
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QAChecker:
    """
    Quality Assurance checker for video generation pipeline.
    Validates audio sync, character consistency, and video quality.
    """
    
    def __init__(self):
        self.tolerance = 0.5  # seconds tolerance for audio sync
        self.expected_video_duration = 300  # 5 minutes in seconds
        self.min_video_duration = 240  # 4 minutes minimum
        self.max_video_duration = 360  # 6 minutes maximum
    
    def validate_audio_sync(self, audio_file: str, expected_duration: float) -> Dict[str, any]:
        """
        Check if audio duration matches expected timing.
        
        Args:
            audio_file: Path to the audio file
            expected_duration: Expected duration in seconds
            
        Returns:
            Dict with validation results
        """
        try:
            if not os.path.exists(audio_file):
                return {
                    "valid": False,
                    "error": f"Audio file not found: {audio_file}",
                    "actual_duration": None,
                    "expected_duration": expected_duration
                }
            
            # Load audio file and get duration
            audio_clip = moviepy.AudioFileClip(audio_file)
            actual_duration = audio_clip.duration
            audio_clip.close()
            
            # Check if duration is within tolerance
            duration_diff = abs(actual_duration - expected_duration)
            is_valid = duration_diff <= self.tolerance
            
            return {
                "valid": is_valid,
                "actual_duration": actual_duration,
                "expected_duration": expected_duration,
                "duration_diff": duration_diff,
                "tolerance": self.tolerance,
                "message": f"Audio duration: {actual_duration:.2f}s (expected: {expected_duration:.2f}s)"
            }
            
        except Exception as e:
            logger.error(f"Error validating audio sync for {audio_file}: {str(e)}")
            return {
                "valid": False,
                "error": f"Error processing audio file: {str(e)}",
                "actual_duration": None,
                "expected_duration": expected_duration,
                "message": f"Error processing audio file: {str(e)}"
            }
    
    def validate_character_consistency(self, dialogues: List[Dict]) -> Dict[str, any]:
        """
        Ensure character voices and styles are consistent throughout the video.
        
        Args:
            dialogues: List of dialogue dictionaries with character information
            
        Returns:
            Dict with validation results
        """
        try:
            if not dialogues:
                return {
                    "valid": False,
                    "error": "No dialogues provided for validation"
                }
            
            character_voices = {}
            character_styles = {}
            issues = []
            
            for dialogue_set in dialogues:
                if "dialogues" not in dialogue_set:
                    issues.append("Missing 'dialogues' key in dialogue set")
                    continue
                
                for dialogue in dialogue_set["dialogues"]:
                    if "character" not in dialogue:
                        issues.append("Missing character information in dialogue")
                        continue
                    
                    character = dialogue["character"]
                    
                    # Check voice consistency
                    if "tts_voice" in dialogue:
                        if character in character_voices:
                            if character_voices[character] != dialogue["tts_voice"]:
                                issues.append(f"Voice inconsistency for {character}: {character_voices[character]} vs {dialogue['tts_voice']}")
                        else:
                            character_voices[character] = dialogue["tts_voice"]
                    
                    # Check style consistency
                    if "voice_style" in dialogue:
                        if character in character_styles:
                            if character_styles[character] != dialogue["voice_style"]:
                                issues.append(f"Style inconsistency for {character}: {character_styles[character]} vs {dialogue['voice_style']}")
                        else:
                            character_styles[character] = dialogue["voice_style"]
            
            is_valid = len(issues) == 0
            
            return {
                "valid": is_valid,
                "character_voices": character_voices,
                "character_styles": character_styles,
                "issues": issues,
                "message": f"Found {len(issues)} consistency issues" if issues else "All characters consistent"
            }
            
        except Exception as e:
            logger.error(f"Error validating character consistency: {str(e)}")
            return {
                "valid": False,
                "error": f"Error processing character consistency: {str(e)}"
            }
    
    def validate_video_quality(self, video_path: str) -> Dict[str, any]:
        """
        Check final video specifications and quality.
        
        Args:
            video_path: Path to the generated video file
            
        Returns:
            Dict with validation results
        """
        try:
            if not os.path.exists(video_path):
                return {
                    "valid": False,
                    "error": f"Video file not found: {video_path}",
                    "duration": None,
                    "resolution": None,
                    "file_size": None
                }
            
            # Load video and get specifications
            video_clip = moviepy.VideoFileClip(video_path)
            duration = video_clip.duration
            resolution = (video_clip.w, video_clip.h)
            video_clip.close()
            
            # Get file size
            file_size = os.path.getsize(video_path) / (1024 * 1024)  # Size in MB
            
            # Validate duration
            duration_valid = self.min_video_duration <= duration <= self.max_video_duration
            
            # Validate resolution (minimum 720p)
            resolution_valid = resolution[0] >= 1280 and resolution[1] >= 720
            
            # Validate file size (reasonable size for 5-minute video)
            size_valid = file_size > 0 and file_size < 500  # Less than 500MB
            
            is_valid = duration_valid and resolution_valid and size_valid
            
            issues = []
            if not duration_valid:
                issues.append(f"Duration {duration:.2f}s outside acceptable range ({self.min_video_duration}-{self.max_video_duration}s)")
            if not resolution_valid:
                issues.append(f"Resolution {resolution[0]}x{resolution[1]} below minimum 1280x720")
            if not size_valid:
                issues.append(f"File size {file_size:.2f}MB seems unreasonable")
            
            return {
                "valid": is_valid,
                "duration": duration,
                "resolution": resolution,
                "file_size_mb": file_size,
                "issues": issues,
                "message": f"Video: {duration:.2f}s, {resolution[0]}x{resolution[1]}, {file_size:.2f}MB"
            }
            
        except Exception as e:
            logger.error(f"Error validating video quality for {video_path}: {str(e)}")
            return {
                "valid": False,
                "error": f"Error processing video file: {str(e)}",
                "duration": None,
                "resolution": None,
                "file_size": None,
                "message": f"Error processing video file: {str(e)}"
            }
    
    def run_full_qa_check(self, 
                          audio_files: List[str] = None,
                          expected_durations: List[float] = None,
                          dialogues: List[Dict] = None,
                          video_path: str = None) -> Dict[str, any]:
        """
        Run comprehensive QA check on all components.
        
        Args:
            audio_files: List of audio file paths
            expected_durations: List of expected durations for each audio file
            dialogues: List of dialogue dictionaries
            video_path: Path to final video file
            
        Returns:
            Dict with comprehensive QA results
        """
        results = {
            "overall_valid": True,
            "audio_checks": [],
            "character_consistency": None,
            "video_quality": None,
            "summary": []
        }
        
        # Validate audio files
        if audio_files and expected_durations:
            for i, (audio_file, expected_duration) in enumerate(zip(audio_files, expected_durations)):
                audio_result = self.validate_audio_sync(audio_file, expected_duration)
                results["audio_checks"].append(audio_result)
                if not audio_result["valid"]:
                    results["overall_valid"] = False
                    results["summary"].append(f"Audio {i+1}: FAILED - {audio_result.get('error', 'Duration mismatch')}")
                else:
                    results["summary"].append(f"Audio {i+1}: PASSED")
        
        # Validate character consistency
        if dialogues:
            char_result = self.validate_character_consistency(dialogues)
            results["character_consistency"] = char_result
            if not char_result["valid"]:
                results["overall_valid"] = False
                results["summary"].append(f"Character Consistency: FAILED - {len(char_result.get('issues', []))} issues")
            else:
                results["summary"].append("Character Consistency: PASSED")
        
        # Validate video quality
        if video_path:
            video_result = self.validate_video_quality(video_path)
            results["video_quality"] = video_result
            if not video_result["valid"]:
                results["overall_valid"] = False
                results["summary"].append(f"Video Quality: FAILED - {len(video_result.get('issues', []))} issues")
            else:
                results["summary"].append("Video Quality: PASSED")
        
        return results
