import json
import pytest
from model.repository.level_repository import LevelRepository
from model.model.level import Level
from pathlib import Path


@pytest.fixture
def tmp_levels_file(tmp_path: Path) -> str:
    data = [
        {
            "description": "First level",
            "dimensions": [2, 2],
            "solution": [0, 3],
            "axis_order": [0, 1]
        },
        {
            "description": "Second level",
            "dimensions": [1, 3],
            "solution": [1]
        }
    ]
    path = tmp_path / "levels.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return str(path)


def test_init_nonexistent() -> None:
    with pytest.raises(FileNotFoundError):
        LevelRepository("nonexistent.json")

def test_init_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{ not: valid json }", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        LevelRepository(str(path))

def test_init_json_not_list(tmp_path: Path) -> None:
    path = tmp_path / "obj.json"
    path.write_text(json.dumps({"description": "x"}), encoding="utf-8")
    with pytest.raises(TypeError):
        LevelRepository(str(path))

def test_init_empty_list(tmp_path: Path) -> None:
    path = tmp_path / "empty.json"
    path.write_text("[]", encoding="utf-8")
    repo = LevelRepository(str(path))
    assert repo.get_all_levels() == []
    assert repo.get_level_by_number(0) is None

def test_missing_description_key(tmp_path: Path) -> None:
    data = [
        {"dimensions": [1], "solution": [0]}
    ]
    path = tmp_path / "missing.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(KeyError):
        LevelRepository(str(path))

def test_invalid_dimensions_type(tmp_path: Path) -> None:
    data = [
        {"description": "d", "dimensions": "not a list", "solution": [0]}
    ]
    path = tmp_path / "inv_dims.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(TypeError):
        LevelRepository(str(path))

def test_init_and_load(tmp_levels_file: str) -> None:
    repo = LevelRepository(tmp_levels_file)
    all_levels = repo.get_all_levels()
    assert isinstance(all_levels, list)
    assert len(all_levels) == 2
    assert all(isinstance(level, Level) for level in all_levels)

def test_level_fields(tmp_levels_file: str) -> None:
    repo = LevelRepository(tmp_levels_file)
    l0 = repo.get_level_by_number(0)
    assert l0.description == "First level"
    assert l0.dimensions ==(2, 2)
    assert l0.solution == [0, 3]
    assert l0.axis_order == [0, 1]

    l1 = repo.get_level_by_number(1)
    assert l1.description == "Second level"
    assert l1.dimensions == (1, 3)
    assert l1.solution == [1]
    assert l1.axis_order is None

def test_get_all_levels_copy(tmp_levels_file: str) -> None:
    repo = LevelRepository(tmp_levels_file)
    all1 = repo.get_all_levels()
    all2 = repo.get_all_levels()
    assert all1 is not all2
    assert all1 == all2

def test_get_level_by_number_bounds(tmp_levels_file: str) -> None:
    repo = LevelRepository(tmp_levels_file)
    assert repo.get_level_by_number(-1) is None
    assert repo.get_level_by_number(2) is None
    assert repo.get_level_by_number(1) is not None

def test_ignore_extra_fields(tmp_path: Path) -> None:
    data = [
        {
            "description": "d",
            "dimensions": [1, 2],
            "solution": [0],
            "foo": "bar",
            "axis_order": [1,0]
        }
    ]
    path = tmp_path / "extra.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    repo = LevelRepository(str(path))
    lvl = repo.get_level_by_number(0)
    assert isinstance(lvl, Level)
    assert not hasattr(lvl, "foo")  

def test_multiple_instances(tmp_path: Path) -> None:
    data = [
        {"description": "d1", "dimensions": [1], "solution": [0]},
        {"description": "d2", "dimensions": [2], "solution": [1]}
    ]
    path = tmp_path / "multi.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    repo1 = LevelRepository(str(path))
    repo2 = LevelRepository(str(path))
    all1 = repo1.get_all_levels()
    all1[0].description = "hacked"
    assert repo2.get_all_levels()[0].description == "d1"
