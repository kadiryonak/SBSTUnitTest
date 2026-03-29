import pytest
from src.algorithms.algorithm_base import SearchAlgorithm

class ConcreteAlgorithm(SearchAlgorithm):
    """Concrete implementation for testing the base class."""
    def initialize_population(self):
        return super().initialize_population()
    
    def evaluate_fitness(self, individual, sut_class):
        return super().evaluate_fitness(individual, sut_class)
    
    def run(self, sut_class):
        return super().run(sut_class)

def test_search_algorithm_init_sets_attributes():
    # Arrange
    pop_size = 50
    gens = 20
    mut_rate = 0.5

    # Act
    # Can't instantiate SearchAlgorithm directly, so use ConcreteAlgorithm
    alg = ConcreteAlgorithm(pop_size, gens, mut_rate)

    # Assert
    assert alg.population_size == pop_size
    assert alg.generations == gens
    assert alg.mutation_rate == mut_rate

def test_search_algorithm_abstract_methods_raise_not_implemented():
    # Arrange
    alg = ConcreteAlgorithm(10, 10, 0.1)

    # Act & Assert
    with pytest.raises(NotImplementedError):
        alg.initialize_population()
    
    with pytest.raises(NotImplementedError):
        alg.evaluate_fitness(None, None)
    
    with pytest.raises(NotImplementedError):
        alg.run(None)
