import pytest
from pathlib import Path
from src.search_space_resolver import _normalize_weights, _filter_methods, resolve_class_meta
from src.models import CLASS_META

def test_normalize_weights_uniform():
    # Arrange
    methods = [{"name": "m1"}, {"name": "m2"}]
    base_weights = {}

    # Act
    weights = _normalize_weights(methods, base_weights)

    # Assert
    assert weights == {"m1": 0.5, "m2": 0.5}

def test_normalize_weights_proportional():
    # Arrange
    methods = [{"name": "m1"}, {"name": "m2"}]
    base_weights = {"m1": 2.0, "m2": 8.0}

    # Act
    weights = _normalize_weights(methods, base_weights)

    # Assert
    assert weights == {"m1": 0.2, "m2": 0.8}

def test_normalize_weights_empty():
    # Act
    assert _normalize_weights([], {}) == {}

def test_filter_methods_no_target():
    # Arrange
    methods = [{"name": "m1"}, {"name": "m2"}]
    
    # Act
    result = _filter_methods(methods, None)

    # Assert
    assert result == methods

def test_filter_methods_with_target():
    # Arrange
    methods = [{"name": "m1"}, {"name": "m2"}]
    
    # Act
    result = _filter_methods(methods, "m2")

    # Assert
    assert len(result) == 1
    assert result[0]["name"] == "m2"

def test_filter_methods_missing_raises():
    # Arrange
    methods = [{"name": "m1"}]
    
    # Act & Assert
    with pytest.raises(ValueError, match="Method not found"):
        _filter_methods(methods, "non_existent")

def test_resolve_class_meta_calculator():
    # Arrange
    sut_path = str(Path("calculator.py").resolve())

    # Act
    meta = resolve_class_meta(sut_path, class_name="Calculator")

    # Assert
    assert meta.class_name == "Calculator"
    assert len(meta.methods) > 0
    # Check if method weights are normalized
    assert abs(sum(meta.method_weights.values()) - 1.0) < 1e-9
    # Check if global weights are preserved
    assert meta.object_names == CLASS_META.object_names
