import pytest
import argparse
from unittest.mock import MagicMock, patch
from pathlib import Path
from src.main import build_parser, run_generation

def test_build_parser_defaults():
    # Act
    parser = build_parser()
    args = parser.parse_args([])

    # Assert
    assert args.population_size == 80
    assert args.generations == 40
    assert args.mutation_rate == 0.1
    assert "calculator.py" in args.sut_file

def test_build_parser_custom_values():
    # Act
    parser = build_parser()
    args = parser.parse_args([
        "--population-size", "100",
        "--generations", "50",
        "--mutation-rate", "0.2"
    ])

    # Assert
    assert args.population_size == 100
    assert args.generations == 50
    assert args.mutation_rate == 0.2

@patch("src.main.GeneticAlgorithm")
@patch("src.main.load_sut_class")
@patch("src.main.resolve_class_meta")
def test_run_generation_calls_ga(mock_resolve, mock_load, mock_ga_class):
    # Arrange
    mock_ga_instance = MagicMock()
    mock_ga_class.return_value = mock_ga_instance
    mock_ga_instance.run.return_value = {"test_suite": [], "fitness": 0.0}
    mock_ga_instance.render_pytest.return_value = "# generated test content"
    
    mock_sut_class = MagicMock()
    mock_sut_class.__name__ = "Calculator"
    mock_load.return_value = mock_sut_class
    
    args = argparse.Namespace(
        sut_file="calculator.py",
        class_name=None,
        method=None,
        population_size=10,
        generations=5,
        mutation_rate=0.1,
        max_test_suite_size=10,
        max_statement_count=20,
        tournament_size=3,
        elite_count=2
    )

    # Act
    result = run_generation(args)

    # Assert
    mock_ga_class.assert_called_once()
    mock_ga_instance.run.assert_called_once_with(mock_sut_class)
    mock_ga_instance.render_pytest.assert_called_once()
    assert "output_file" in result
    assert result["generated"] == "# generated test content"
    assert result["class_name"] == "Calculator"
