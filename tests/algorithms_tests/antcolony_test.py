import pytest
from src.algorithms.antcolony import AntColonyOptimization

def test_ant_colony_optimization_init():
    # Arrange
    pop_size = 30
    gens = 10
    mut_rate = 0.2

    # Act
    aco = AntColonyOptimization(pop_size, gens, mut_rate)

    # Assert
    assert aco.population_size == pop_size
    assert aco.generations == gens
    assert aco.mutation_rate == mut_rate

def test_ant_colony_methods_run_without_error():
    # Arrange
    aco = AntColonyOptimization(10, 5, 0.1)

    # Act & Assert
    aco.initialize_population()
    aco.evaluate_fitness(None, None)
    aco.run(None)
