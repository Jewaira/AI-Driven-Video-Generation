from typing import Dict, List, TypedDict

from ..tools.curriculum_generator import CurriculumGenerator
from ..tools.dialogue_generator import DialogueGenerator
from ..tools.tts_generator import TTSGenerator
from ..tools.image_generator import ImageGenerator
from ..tools.video_assembler import VideoAssembler
from ..database.character_manager import CharacterManager
from ..utils.qa_checker import QAChecker
from langgraph.graph import StateGraph, START, END


class VideoState(TypedDict):
    """State container for the video generation workflow.

    Fields are populated progressively by the agent's nodes across the
    curriculum, dialogue, TTS, image, and final video assembly steps.
    """

    # Input topic for the video
    topic: str

    # Structured curriculum generated for the topic
    curriculum: List[Dict]

    # Collection of dialogue structures per subtopic/scene
    dialogues: List[Dict]

    # Paths to audio files generated from dialogue lines
    audio_files: List[str]

    # Paths to images generated for scenes/visuals
    image_files: List[str]

    # Path to the final rendered video output
    final_video: str

    # Character metadata loaded from the database
    characters: List[Dict]

    # QA validation results
    qa_results: Dict


def curriculum_node(state: VideoState) -> Dict:
    """Generate curriculum structure for the given topic."""
    curriculum_tool = CurriculumGenerator()
    curriculum = curriculum_tool._run(state["topic"])
    return {"curriculum": curriculum}


def dialogue_node(state: VideoState) -> Dict:
    """Generate dialogue for each subtopic using available characters."""
    dialogue_tool = DialogueGenerator()
    characters = CharacterManager().get_all_characters()
    dialogues = []
    
    for subtopic in state["curriculum"]:
        dialogue = dialogue_tool._run(subtopic, characters)
        dialogues.append(dialogue)
    
    return {"dialogues": dialogues, "characters": characters}


def dialogue_qa_node(state: VideoState) -> Dict:
    """Validate character consistency in generated dialogues."""
    qa_checker = QAChecker()
    qa_results = qa_checker.validate_character_consistency(state["dialogues"])
    
    # Log QA results
    if not qa_results["valid"]:
        print(f"⚠️  Dialogue QA Issues: {qa_results.get('message', 'Unknown error')}")
        if "issues" in qa_results:
            for issue in qa_results["issues"]:
                print(f"   - {issue}")
    else:
        print(" Dialogue QA: Character consistency validated")
    
    return {"qa_results": qa_results}


def tts_node(state: VideoState) -> Dict:
    """Generate audio files from dialogue lines."""
    tts_tool = TTSGenerator()
    audio_files = []
    
    for dialogue_set in state["dialogues"]:
        for line in dialogue_set["dialogues"]:
            audio_path = tts_tool._run(line)
            audio_files.append(audio_path)
    
    return {"audio_files": audio_files}


def audio_qa_node(state: VideoState) -> Dict:
    """Validate audio files for sync and quality."""
    qa_checker = QAChecker()
    
    # Calculate expected durations based on dialogue text length
    expected_durations = []
    for dialogue_set in state["dialogues"]:
        for line in dialogue_set["dialogues"]:
            # Rough estimate: 150 words per minute
            word_count = len(line.get("text", "").split())
            expected_duration = (word_count / 150) * 60  # Convert to seconds
            expected_durations.append(expected_duration)
    
    # Validate each audio file
    audio_qa_results = []
    for i, (audio_file, expected_duration) in enumerate(zip(state["audio_files"], expected_durations)):
        result = qa_checker.validate_audio_sync(audio_file, expected_duration)
        audio_qa_results.append(result)
        
        if not result["valid"]:
            print(f" Audio QA Issue {i+1}: {result.get('message', 'Unknown error')}")
        else:
            print(f" Audio QA {i+1}: Duration validated ({result['actual_duration']:.2f}s)")
    
    return {"qa_results": {"audio_checks": audio_qa_results}}


def image_node(state: VideoState) -> Dict:
    """Generate images for scenes and characters."""
    image_tool = ImageGenerator()
    image_files = []
    
    for dialogue_set in state["dialogues"]:
        # Use scene_description and first character for image generation
        scene_description = dialogue_set["scene_description"]
        character_info = state["characters"][0] if state["characters"] else {}
        image_path = image_tool._run(scene_description, character_info)
        image_files.append(image_path)
    
    return {"image_files": image_files}


def video_node(state: VideoState) -> Dict:
    """Assemble final video from audio, images, and dialogue data."""
    video_tool = VideoAssembler()
    final_video = video_tool._run(
        state["audio_files"], 
        state["image_files"], 
        state["dialogues"]
    )
    return {"final_video": final_video}


def final_qa_node(state: VideoState) -> Dict:
    """Run comprehensive QA check on the final video."""
    qa_checker = QAChecker()
    
    # Calculate expected durations for audio validation
    expected_durations = []
    for dialogue_set in state["dialogues"]:
        for line in dialogue_set["dialogues"]:
            word_count = len(line.get("text", "").split())
            expected_duration = (word_count / 150) * 60
            expected_durations.append(expected_duration)
    
    # Run full QA check
    qa_results = qa_checker.run_full_qa_check(
        audio_files=state["audio_files"],
        expected_durations=expected_durations,
        dialogues=state["dialogues"],
        video_path=state["final_video"]
    )
    
    # Print comprehensive QA summary
    print("\n" + "="*50)
    print(" FINAL QA CHECK RESULTS")
    print("="*50)
    
    for summary_item in qa_results["summary"]:
        if "FAILED" in summary_item:
            print(f" {summary_item}")
        else:
            print(f"✅ {summary_item}")
    
    if qa_results["overall_valid"]:
        print("\n🎉 All QA checks passed! Video is ready for production.")
    else:
        print("\n Some QA checks failed. Please review the issues above.")
    
    print("="*50)
    
    return {"qa_results": qa_results}


def create_video_agent():
    """Create and return the video generation agent graph."""
    graph = StateGraph(VideoState)
    
    # Add nodes
    graph.add_node("curriculum", curriculum_node)
    graph.add_node("dialogue", dialogue_node)
    graph.add_node("dialogue_qa", dialogue_qa_node)
    graph.add_node("tts", tts_node)
    graph.add_node("audio_qa", audio_qa_node)
    graph.add_node("image", image_node)
    graph.add_node("video", video_node)
    graph.add_node("final_qa", final_qa_node)
    
    graph.add_edge(START, "curriculum")
    graph.add_edge("curriculum", "dialogue")
    graph.add_edge("dialogue", "dialogue_qa")
    graph.add_edge("dialogue_qa", "tts")
    graph.add_edge("tts", "audio_qa")
    graph.add_edge("audio_qa", "image")
    graph.add_edge("image", "video")
    graph.add_edge("video", "final_qa")
    graph.add_edge("final_qa", END)
    
    return graph.compile()
