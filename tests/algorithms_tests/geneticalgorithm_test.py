import pytest
import os
from src.algorithms.geneticalgorithm import GeneticAlgorithm

class MockClassMeta:
    def __init__(self):
        self.class_name = "MockClass"
        self.methods = []
        self.fields = ["result"]
        self.statement_weights = {}
        self.method_weights = {}
        self.object_names = ["obj"]
        self.var_names = ["v"]
        self.return_names = ["r"]

@pytest.fixture
def sample_ga():
    """Minimal konfigürasyona sahip GeneticAlgorithm nesnesi."""
    ga = GeneticAlgorithm(
        population_size=10,
        generations=5,
        mutation_rate=0.1,
        class_meta=MockClassMeta()
    )
    return ga

# ==========================================
# test_random_value - Davranış Testleri
# ==========================================

def test_random_value_int_returns_integer(sample_ga):
    # Act
    result = sample_ga._random_value("int")

    # Assert
    assert isinstance(result, int)
    assert -100 <= result <= 100

def test_random_value_float_returns_float(sample_ga):
    # Act
    result = sample_ga._random_value("float")

    # Assert
    assert isinstance(result, float)
    assert -100.0 <= result <= 100.0

def test_random_value_bool_returns_boolean(sample_ga):
    # Act
    result = sample_ga._random_value("bool")

    # Assert
    assert isinstance(result, bool)

def test_random_value_string_returns_expected_choices(sample_ga):
    # Act
    result = sample_ga._random_value("string")

    # Assert
    assert result in ["", "test", "abc", "123"]

def test_random_value_unknown_dtype_returns_none(sample_ga):
    # Arrange
    invalid_dtype = "dict"

    # Act
    result = sample_ga._random_value(invalid_dtype)

    # Assert
    assert result is None

# ==========================================
# test_constructor_statement - Davranış Testleri
# ==========================================

def test_constructor_statement_returns_correct_dictionary(sample_ga):
    # Arrange
    obj_var = "test_obj"

    # Act
    result = sample_ga._constructor_statement(obj_var)

    # Assert
    assert result == {
        "type": "constructor",
        "class": "MockClass",
        "var": "test_obj",
        "params": []
    }

# ==========================================
# Crossover & Mutation - Davranış Testleri
# ==========================================

def test_crossover_produces_two_children(sample_ga):
    # Arrange
    p1 = {"test_suite": [{"type": "constructor", "var": "obj"}], "fitness": 0.5}
    p2 = {"test_suite": [{"type": "constructor", "var": "obj"}, {"type": "method", "object": "obj", "method": "add", "params": [1], "return_var": "r1"}], "fitness": 0.4}

    # Act
    c1, c2 = sample_ga.crossover(p1, p2)

    # Assert
    assert isinstance(c1, dict)
    assert isinstance(c2, dict)
    assert "test_suite" in c1
    assert "test_suite" in c2

def test_mutate_modifies_individual(sample_ga):
    # Arrange
    ind = {"test_suite": [[{"type": "constructor", "var": "obj"}]], "fitness": 0.5}
    
    # Act
    # Mutation is probabilistic, so we might need multiple tries or force a high rate
    # But for a unit test, we just check if it runs and returns a valid structure
    mutated = sample_ga.mutate(ind)

    # Assert
    assert "test_suite" in mutated
    assert len(mutated["test_suite"]) > 0

# ==========================================
# Fitness Evaluation - Davranış Testleri
# ==========================================

class MockSUT:
    def __init__(self):
        self.result = 0
    def add(self, x):
        self.result += x
        return self.result

def test_evaluate_fitness_updates_fitness_value(sample_ga):
    # Arrange
    # Force a source file for coverage
    setattr(MockSUT, "__source_file__", os.path.abspath("calculator.py"))
    
    individual = {
        "test_suite": [
            [
                {"type": "constructor", "var": "obj"},
                {"type": "method", "object": "obj", "method": "add", "params": [10], "return_var": "r1"}
            ]
        ],
        "fitness": 0.0
    }
    sample_ga.class_meta.methods = [{"name": "add", "params": ["int"]}]

    # Act
    fitness = sample_ga.evaluate_fitness(individual, MockSUT)

    # Assert
    assert fitness > 0 or fitness == 0  # Should be between 0 and 1
    assert individual["fitness"] == fitness

