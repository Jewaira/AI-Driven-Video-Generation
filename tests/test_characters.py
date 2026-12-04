from src.database.character_manager import CharacterManager
from src.database.models import DatabaseManager


def test_default_characters_are_created(tmp_path):
    db_path = str(tmp_path / "data" / "characters.db")
    DatabaseManager(db_path)
    characters = CharacterManager(db_path).get_all_characters()
    names = {c["name"]: c["tts_voice"] for c in characters}
    assert names == {"Alex": "alloy", "Sarah": "nova"}


def test_get_character_by_id(tmp_path):
    db_path = str(tmp_path / "data" / "characters.db")
    DatabaseManager(db_path)
    manager = CharacterManager(db_path)
    assert manager.get_character(1)["name"] == "Alex"
    assert manager.get_character(99) is None


def test_fresh_clone_creates_database(tmp_path):
    # On a fresh clone there is no data/characters.db yet
    db_path = str(tmp_path / "data" / "characters.db")
    characters = CharacterManager(db_path).get_all_characters()
    assert len(characters) == 2
