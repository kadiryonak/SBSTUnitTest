import pytest
import os
import inspect
from pathlib import Path
from src.models import (
    ClassMeta, 
    _annotation_to_dtype, 
    _extract_fields_from_init, 
    load_sut_class,
    build_class_meta_from_source
)

# Dummy class for testing _extract_fields_from_init and _annotation_to_dtype
class DummySUT:
    def __init__(self, a: int, b: str):
        self.field_a = a
        self.field_b = b
        self.result = 0

    def add(self, x: int) -> int:
        return x + 1

def test_class_meta_init():
    # Arrange & Act
    meta = ClassMeta(
        class_name="Test",
        constructor={"name": "Test", "params": []},
        methods=[],
        fields=["f1"],
        object_names=["obj"],
        var_names=["v"],
        return_names=["r"]
    )

    # Assert
    assert meta.class_name == "Test"
    assert meta.statement_weights["method"] == 0.75  # Default value

def test_annotation_to_dtype():
    # Assert
    assert _annotation_to_dtype(int) == "int"
    assert _annotation_to_dtype(float) == "float"
    assert _annotation_to_dtype(bool) == "bool"
    assert _annotation_to_dtype(str) == "string"
    assert _annotation_to_dtype(inspect._empty) == "int"
    assert _annotation_to_dtype(dict) == "int"  # Fallback

def test_extract_fields_from_init():
    # Act
    fields = _extract_fields_from_init(DummySUT)

    # Assert
    assert "field_a" in fields
    assert "field_b" in fields
    assert "result" in fields
    assert "self" not in fields

def test_load_sut_class_with_calculator():
    # Arrange
    sut_path = str(Path("calculator.py").resolve())
    
    # Act
    sut_class = load_sut_class(sut_path, class_name="Calculator")

    # Assert
    assert sut_class.__name__ == "Calculator"
    assert hasattr(sut_class, "add")

def test_load_sut_class_invalid_path_raises():
    # Act & Assert
    with pytest.raises(FileNotFoundError):
        load_sut_class("non_existent_file.py")

def test_load_sut_class_invalid_class_raises():
    # Arrange
    sut_path = str(Path("calculator.py").resolve())

    # Act & Assert
    with pytest.raises(ValueError, match="Class not found"):
        load_sut_class(sut_path, class_name="NonExistentClass")

def test_build_class_meta_from_source_with_calculator():
    # Arrange
    sut_path = str(Path("calculator.py").resolve())

    # Act
    meta = build_class_meta_from_source(sut_path, class_name="Calculator")

    # Assert
    assert meta.class_name == "Calculator"
    assert any(m["name"] == "add" for m in meta.methods)
    assert "result" in meta.fields
