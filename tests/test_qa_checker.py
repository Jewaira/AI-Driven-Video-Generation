from src.utils.qa_checker import QAChecker


def make_dialogues(*lines):
    return [{"dialogues": list(lines)}]


def test_consistent_characters_pass():
    dialogues = make_dialogues(
        {"character": "Alex", "tts_voice": "alloy", "voice_style": "formal and clear"},
        {"character": "Sarah", "tts_voice": "nova", "voice_style": "conversational"},
        {"character": "Alex", "tts_voice": "alloy", "voice_style": "formal and clear"},
    )
    result = QAChecker().validate_character_consistency(dialogues)
    assert result["valid"] is True
    assert result["issues"] == []
    assert result["character_voices"] == {"Alex": "alloy", "Sarah": "nova"}


def test_voice_change_is_flagged():
    dialogues = make_dialogues(
        {"character": "Alex", "tts_voice": "alloy"},
        {"character": "Alex", "tts_voice": "nova"},
    )
    result = QAChecker().validate_character_consistency(dialogues)
    assert result["valid"] is False
    assert any("Voice inconsistency for Alex" in issue for issue in result["issues"])


def test_missing_character_is_flagged():
    result = QAChecker().validate_character_consistency(make_dialogues({"text": "Hello"}))
    assert result["valid"] is False
    assert "Missing character information in dialogue" in result["issues"]


def test_empty_dialogues_fail():
    result = QAChecker().validate_character_consistency([])
    assert result["valid"] is False


def test_missing_audio_file_fails(tmp_path):
    missing = tmp_path / "nope.mp3"
    result = QAChecker().validate_audio_sync(str(missing), expected_duration=5.0)
    assert result["valid"] is False
    assert "not found" in result["error"]
