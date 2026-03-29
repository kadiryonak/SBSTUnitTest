import pytest
from src.algorithms.artificalbeecolony import ArtficialBeeColony

def test_artficial_bee_colony_init():
    # Arrange
    pop_size = 40
    gens = 15
    mut_rate = 0.3

    # Act
    abc = ArtficialBeeColony(pop_size, gens, mut_rate)

    # Assert
    assert abc.population_size == pop_size
    assert abc.generations == gens
    assert abc.mutation_rate == mut_rate

def test_artficial_bee_colony_methods_run_without_error():
    # Arrange
    abc = ArtficialBeeColony(10, 5, 0.1)

    # Act & Assert
    abc.initialize_population()
    abc.evaluate_fitness(None, None)
    abc.run(None)
