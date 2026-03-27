from abc import ABC, abstractmethod


class SearchAlgorithm(ABC):
    def __init__(self, population_size, generations, mutation_rate):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate

    @abstractmethod
    def initialize_population(self):
        raise NotImplementedError

    @abstractmethod
    def evaluate_fitness(self, individual, sut_class):
        raise NotImplementedError

    @abstractmethod
    def run(self, sut_class):
        raise NotImplementedError
