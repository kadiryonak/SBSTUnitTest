import random
import copy
import os
import coverage
import inspect
from algorithms.algorithm_base import SearchAlgorithm
from models import CLASS_META

class GeneticAlgorithm(SearchAlgorithm):

    def __init__(self, population_size, generations, mutation_rate,
                 max_test_suite_size=10, max_statement_count=20,
                 tournament_size=3, elite_count=2,
                 assert_probability=0.3, class_meta=None):
        super().__init__(population_size, generations, mutation_rate)
        self.max_test_suite_size = max_test_suite_size
        self.max_statement_count = max_statement_count
        self.tournament_size = tournament_size 
        self.elite_count = elite_count          
        self.coverage_archive = set()
        self.branch_archive = set()
        self.assert_probability = assert_probability
        self.class_meta = class_meta or CLASS_META

    def initialize_population(self):
        population = []
        for _ in range(self.population_size):
            individual = self.create_individual()
            population.append(individual)
        return population

    def create_individual(self):
        n = random.randint(1, self.max_test_suite_size)
        test_suite = [self._create_test_scenario() for _ in range(n)]
        return {"test_suite": test_suite, "fitness": 0.0}

    def _create_test_scenario(self):
        obj_var = self._object_name()
        l = random.randint(1, self.max_statement_count)
        statements = [self._constructor_statement(obj_var)]
        for _ in range(l - 1):
            stmt_type = self._choose_statement_type()
            statements.append(self._create_statement(stmt_type, obj_var))
        return self._ensure_method_call(statements)

    def _choose_statement_type(self):
        weights = getattr(self.class_meta, "statement_weights", None) or {}
        stmt_types = ["primitive", "method", "field", "assignment"]
        probs = [max(0.0, float(weights.get(t, 0.0))) for t in stmt_types]
        if sum(probs) <= 0:
            return random.choice(stmt_types)
        return random.choices(stmt_types, weights=probs, k=1)[0]

    def _choose_method_meta(self):
        methods = self.class_meta.methods
        if not methods:
            return {"name": "clear", "params": []}
        method_weights = getattr(self.class_meta, "method_weights", None) or {}
        weights = [max(0.0, float(method_weights.get(m["name"], 0.0))) for m in methods]
        if sum(weights) <= 0:
            return random.choice(methods)
        return random.choices(methods, weights=weights, k=1)[0]

    def _constructor_statement(self, obj_var):
        return {"type": "constructor", "class": self.class_meta.class_name, "var": obj_var, "params": []}

    def _create_statement(self, stmt_type, obj_var):
        if stmt_type == "primitive":
            dtype = random.choice(["int", "float", "bool", "string"])
            return {"type": "primitive", "dtype": dtype,
                    "var": self._new_var_name(), "value": self._random_value(dtype)}
        elif stmt_type == "method":
            method = self._choose_method_meta()
            return {"type": "method", "object": obj_var, "method": method["name"],
                "params": [self._random_value(p) for p in method["params"]],
                "return_var": self._new_return_name(),
                "assert": True}
        elif stmt_type == "field":
            field = random.choice(self.class_meta.fields)
            return {"type": "field", "object": obj_var, "field": field,
                "var": self._new_var_name(),
                "assert": random.random() < self.assert_probability}
        elif stmt_type == "assignment":
            field = random.choice(self.class_meta.fields)
            return {"type": "assignment", "object": obj_var, "field": field,
                "value": self._random_value("int"),
                "assert": random.random() < self.assert_probability}

    def _random_value(self, dtype):
        if dtype == "int":    return random.randint(-100, 100)
        if dtype == "float":  return round(random.uniform(-100.0, 100.0), 2)
        if dtype == "bool":   return random.choice([True, False])
        if dtype == "string": return random.choice(["", "test", "abc", "123"])
        return None

    def _ensure_method_call(self, scenario):
        has_method = any(stmt.get("type") == "method" for stmt in scenario)
        if has_method:
            return scenario

        constructor = next((stmt for stmt in scenario if stmt.get("type") == "constructor"), None)
        obj_var = constructor["var"] if constructor else self._object_name()
        method_stmt = self._create_statement("method", obj_var)
        if scenario and scenario[0].get("type") == "constructor":
            return [scenario[0], method_stmt] + scenario[1:]
        return [self._constructor_statement(obj_var), method_stmt] + scenario

    def _object_name(self):
        if getattr(self.class_meta, "object_names", None):
            return random.choice(self.class_meta.object_names)
        return "obj"

    def _new_var_name(self):
        if getattr(self.class_meta, "var_names", None):
            return f"{random.choice(self.class_meta.var_names)}{random.randint(0, 99)}"
        return f"v{random.randint(0, 99)}"

    def _new_return_name(self):
        if getattr(self.class_meta, "return_names", None):
            return f"{random.choice(self.class_meta.return_names)}{random.randint(0, 99)}"
        return f"r{random.randint(0, 99)}"

    def _format_literal(self, value):
        return repr(value)

    def _is_numeric(self, value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    def _values_match(self, actual, expected, tol=1e-9):
        if self._is_numeric(actual) and self._is_numeric(expected):
            return abs(float(actual) - float(expected)) <= tol
        return actual == expected

    def _oracle_result(self, method_name, current_result, params):
        """
        Deterministic oracle for Calculator-like stateful methods.
        Returns: {"known": bool, "raises": str|None, "result": any}
        """
        try:
            if method_name == "add" and len(params) >= 1:
                return {"known": True, "raises": None, "result": current_result + params[0]}

            if method_name == "subtract" and len(params) >= 1:
                return {"known": True, "raises": None, "result": current_result - params[0]}

            if method_name == "multiply" and len(params) >= 1:
                return {"known": True, "raises": None, "result": current_result * params[0]}

            if method_name == "divide" and len(params) >= 1:
                if params[0] in (0, 0.0):
                    return {"known": True, "raises": "ValueError", "result": current_result}
                return {"known": True, "raises": None, "result": current_result / params[0]}

            if method_name == "clear":
                return {"known": True, "raises": None, "result": 0}

            if method_name == "adjust_with_threshold" and len(params) >= 2:
                delta, threshold = params[0], params[1]
                result = current_result
                if delta > threshold:
                    result += delta
                elif delta == threshold:
                    result += 1
                else:
                    result -= abs(delta)

                if result > 100:
                    result = 100
                elif result < -100:
                    result = -100
                return {"known": True, "raises": None, "result": result}

            if method_name == "guarded_divide" and len(params) >= 3:
                numerator, denominator, clamp = params[0], params[1], params[2]
                if denominator in (0, 0.0):
                    return {"known": True, "raises": "ValueError", "result": current_result}

                ratio = numerator / denominator
                if clamp and ratio > 10:
                    ratio = 10
                elif clamp and ratio < -10:
                    ratio = -10

                result = current_result
                if ratio > 0:
                    result += ratio
                elif ratio < 0:
                    result -= abs(ratio)
                else:
                    result = 0
                return {"known": True, "raises": None, "result": result}

            if method_name == "apply_window" and len(params) >= 3:
                value, lower, upper = params[0], params[1], params[2]
                if lower > upper:
                    return {"known": True, "raises": "ValueError", "result": current_result}

                if value < lower:
                    result = lower
                elif value > upper:
                    result = upper
                else:
                    result = value

                if result % 2 == 0:
                    result += 2
                else:
                    result -= 1
                return {"known": True, "raises": None, "result": result}
        except Exception:
            return {"known": False, "raises": None, "result": current_result}

        return {"known": False, "raises": None, "result": current_result}

    def _append_expected_assert(self, lines, left_expr, expected_value, indent="    "):
        if isinstance(expected_value, float):
            lines.append(
                f"{indent}assert {left_expr} == pytest.approx({self._format_literal(expected_value)}, rel=1e-9, abs=1e-9)"
            )
            return
        lines.append(f"{indent}assert {left_expr} == {self._format_literal(expected_value)}")

    def render_unittest(self, individual, class_name, module_name="calculator"):
        lines = [
            "import unittest",
            f"from {module_name} import {class_name}",
            "",
            "",
            "class GeneratedTests(unittest.TestCase):",
        ]

        for idx, scenario in enumerate(individual["test_suite"], start=1):
            lines.append("")
            lines.append(f"    def test_scenario_{idx}(self):")
            obj_var = next((stmt.get("var") for stmt in scenario if stmt.get("type") == "constructor"), "obj")
            lines.append(f"        {obj_var} = {class_name}()")

            for stmt in scenario:
                stmt_type = stmt.get("type")
                if stmt_type == "constructor":
                    continue
                if stmt_type == "primitive":
                    value = self._format_literal(stmt["value"])
                    lines.append(f"        {stmt['var']} = {value}")
                elif stmt_type == "method":
                    params = ", ".join(self._format_literal(p) for p in stmt["params"])
                    lines.append(
                        f"        {stmt['return_var']} = {stmt['object']}.{stmt['method']}({params})"
                    )
                elif stmt_type == "field":
                    lines.append(f"        {stmt['var']} = {stmt['object']}.{stmt['field']}")
                elif stmt_type == "assignment":
                    value = self._format_literal(stmt["value"])
                    lines.append(f"        {stmt['object']}.{stmt['field']} = {value}")

        lines.append("")
        lines.append("")
        lines.append("if __name__ == '__main__':")
        lines.append("    unittest.main()")
        return "\n".join(lines)

    def _sanitize_method_params(self, method_name, params):
        return params

    def render_pytest(self, individual, class_name, module_name="calculator"):
        lines = [
            "import pytest",
            f"from {module_name} import {class_name}",
            "",
        ]

        for idx, scenario in enumerate(individual["test_suite"], start=1):
            lines.append("")
            lines.append(f"def test_scenario_{idx}():")
            obj_var = next((stmt.get("var") for stmt in scenario if stmt.get("type") == "constructor"), "obj")
            lines.append(f"    {obj_var} = {class_name}()")
            expected_result = 0

            for stmt in scenario:
                stmt_type = stmt.get("type")
                if stmt_type == "constructor":
                    continue
                if stmt_type == "primitive":
                    continue
                elif stmt_type == "method":
                    params = self._sanitize_method_params(stmt["method"], stmt["params"])
                    rendered_params = ", ".join(self._format_literal(p) for p in params)
                    oracle = self._oracle_result(stmt["method"], expected_result, params)
                    if oracle["known"] and oracle["raises"] == "ValueError":
                        lines.append("    with pytest.raises(ValueError):")
                        lines.append(
                            f"        {stmt['object']}.{stmt['method']}({rendered_params})"
                        )
                    else:
                        lines.append(
                            f"    {stmt['return_var']} = {stmt['object']}.{stmt['method']}({rendered_params})"
                        )
                        if oracle["known"]:
                            self._append_expected_assert(lines, stmt["return_var"], oracle["result"], indent="    ")
                            self._append_expected_assert(lines, f"{stmt['object']}.result", oracle["result"], indent="    ")
                            expected_result = oracle["result"]
                        elif stmt.get("assert"):
                            lines.append(f"    assert {stmt['return_var']} is not None")
                elif stmt_type == "field":
                    lines.append(f"    {stmt['var']} = {stmt['object']}.{stmt['field']}")
                    if stmt["field"] == "result":
                        self._append_expected_assert(lines, stmt["var"], expected_result, indent="    ")
                    elif stmt.get("assert"):
                        lines.append(f"    assert {stmt['var']} is not None")
                elif stmt_type == "assignment":
                    value = self._format_literal(stmt["value"])
                    lines.append(f"    {stmt['object']}.{stmt['field']} = {value}")
                    if stmt["field"] == "result":
                        expected_result = stmt["value"]
                        self._append_expected_assert(lines, f"{stmt['object']}.{stmt['field']}", stmt["value"], indent="    ")
                    elif stmt.get("assert"):
                        lines.append(f"    assert {stmt['object']}.{stmt['field']} == {value}")

        return "\n".join(lines)

    def evaluate_fitness(self, individual, sut_class):
        weights = {
            "method": 0.30,
            "branch": 0.30,
            "exception": 0.15,
            "structure": 0.05,
            "assert": 0.20,
        }
        source_file = getattr(sut_class, "__source_file__", None)
        if not source_file:
            try:
                source_file = inspect.getfile(sut_class)
            except TypeError:
                source_file = inspect.getsourcefile(sut_class)
        source_dir = os.path.dirname(source_file)
        cov = coverage.Coverage(branch=True, source=[source_dir], data_file=None)
        cov.start()
        covered_methods = set()
        expected_exceptions = 0
        unexpected_exceptions = 0
        total_method_calls = 0
        total_asserts = 0
        failed_asserts = 0
        assignment_count = 0

        for test_scenario in individual["test_suite"]:
            try:
                obj = None
                local_vars = {}
                expected_result = 0
                for stmt in test_scenario:
                    if stmt["type"] == "constructor":
                        obj = sut_class()
                        local_vars["obj"] = obj
                    elif stmt["type"] == "method" and obj is not None:
                        total_method_calls += 1
                        oracle = self._oracle_result(stmt["method"], expected_result, stmt["params"])
                        if oracle["known"]:
                            total_asserts += 2
                        method = getattr(obj, stmt["method"])
                        try:
                            result = method(*stmt["params"])
                            local_vars[stmt["return_var"]] = result
                            covered_methods.add(stmt["method"])
                            if oracle["known"]:
                                if oracle["raises"]:
                                    failed_asserts += 1
                                else:
                                    if not self._values_match(result, oracle["result"]):
                                        failed_asserts += 1
                                    obj_result = getattr(obj, "result", None)
                                    if not self._values_match(obj_result, oracle["result"]):
                                        failed_asserts += 1
                                    expected_result = oracle["result"]
                        except Exception:
                            if oracle["known"] and oracle["raises"]:
                                expected_exceptions += 1
                                covered_methods.add(stmt["method"])
                            else:
                                unexpected_exceptions += 1
                    elif stmt["type"] == "field" and obj is not None:
                        local_vars[stmt["var"]] = getattr(obj, stmt["field"], None)
                        if stmt["field"] == "result":
                            total_asserts += 1
                            if not self._values_match(local_vars[stmt["var"]], expected_result):
                                failed_asserts += 1
                        elif stmt.get("assert"):
                            total_asserts += 1
                    elif stmt["type"] == "assignment" and obj is not None:
                        setattr(obj, stmt["field"], stmt["value"])
                        assignment_count += 1
                        if stmt["field"] == "result":
                            expected_result = stmt["value"]
                            total_asserts += 1
                            if not self._values_match(getattr(obj, stmt["field"], None), stmt["value"]):
                                failed_asserts += 1
                        elif stmt.get("assert"):
                            total_asserts += 1
            except Exception:
                unexpected_exceptions += 1

        cov.stop()

        total_methods = len(self.class_meta.methods)
        f_method = (total_methods - len(covered_methods)) / max(total_methods, 1)

        novelty_score = 0.0
        try:
            _, executed, _, missing_branches, _ = cov.analysis2(source_file)
            coverage_signature = (
                tuple(sorted(executed)),
                tuple(sorted(missing_branches or [])),
            )
            total_branches = len(executed) + len(missing_branches or [])
            covered_branches = len(executed)
            branch_reward = covered_branches / max(total_branches, 1)
            f_branch = 1.0 - branch_reward

            if coverage_signature in self.coverage_archive:
                # Duplicate coverage should be worse, but not force total collapse.
                f_branch = min(1.0, f_branch + 0.2)
            else:
                self.coverage_archive.add(coverage_signature)

            new_branches = set(executed) - self.branch_archive
            novelty_score = len(new_branches) / max(total_branches, 1)
            self.branch_archive.update(executed)
        except Exception:
            f_branch = 1.0

        f_exception = 1.0 if unexpected_exceptions > 0 else 0.0
        f_structure = 1.0 if total_method_calls == 0 else 0.0
        f_assert = 1.0 if total_asserts == 0 else (failed_asserts / total_asserts)
        base_score = (weights["method"] * f_method +
                      weights["branch"] * f_branch +
                      weights["exception"] * f_exception +
                      weights["structure"] * f_structure +
                      weights["assert"] * f_assert)

        empty_penalty = 0.2 if len(covered_methods) == 0 else 0.0
        assignment_penalty = min(0.3, 0.1 * max(0, assignment_count - 2))
        method_call_reward = 0.05 * min(total_method_calls, 5) / 5.0
        novelty_reward = 0.1 * novelty_score
        expected_exception_reward = 0.05 * min(expected_exceptions, 2)

        f_combined = (
            base_score + empty_penalty + assignment_penalty
            - method_call_reward - novelty_reward - expected_exception_reward
        )
        f_combined = min(1.0, max(0.0, f_combined))

        individual["fitness"] = f_combined
        return f_combined

    # ─────────────────────────────────────────────
    # SELECT PARENTS — Tournament Selection + Elitism
    # ─────────────────────────────────────────────
    def select_parents(self, population):
        """
        Tournament Selection: rastgele tournament_size birey seç,
        en düşük fitness'ı (minimize problem) kazanır.
        Elitism: elite_count kadar en iyi birey direkt sonraki nesle aktarılır.
        """
        # 1. Elitler — fitness'a göre sırala (küçük = iyi), en iyileri al
        sorted_pop = sorted(population, key=lambda x: x["fitness"])
        elites = [copy.deepcopy(ind) for ind in sorted_pop[:self.elite_count]]

        # 2. Geri kalan için turnuva seçimi
        def tournament(pop):
            contestants = random.sample(pop, self.tournament_size)
            return min(contestants, key=lambda x: x["fitness"])  # minimize

        # Popülasyon - elit sayısı kadar ebeveyn çifti üret
        parents = []
        needed = self.population_size - self.elite_count
        for _ in range(needed):
            parent1 = tournament(population)
            parent2 = tournament(population)
            parents.append((parent1, parent2))

        return elites, parents

    # ─────────────────────────────────────────────
    # CROSSOVER — SPR (Bağıl Tek Noktalı Çaprazlama)
    # Tez Bölüm 3.5.4 — en iyi performans gösteren yöntem
    # ─────────────────────────────────────────────
    def crossover(self, parent1, parent2):
        """
        SPR: Her iki ebeveynin boyutuna orantılı ayrım noktası belirlenir.
        AyrimNoktasi = floor(ParentSize * AyrimOrani) + 1
        Bloat kontrolü: MAX_TEST_SUITE_SIZE sınırı korunur.
        """
        suite1 = parent1["test_suite"]
        suite2 = parent2["test_suite"]

        # Orantılı ayrım noktaları (tez formülü)
        ayrim_orani = random.uniform(0, 1)
        nokta1 = int(len(suite1) * ayrim_orani) + 1
        nokta2 = int(len(suite2) * ayrim_orani) + 1

        # Çocuk 1: parent1'in başı + parent2'nin sonu
        child1_suite = suite1[:nokta1] + suite2[nokta2:]
        # Çocuk 2: parent2'nin başı + parent1'in sonu
        child2_suite = suite2[:nokta2] + suite1[nokta1:]

        # Bloat kontrolü — tez s.39: MAX_TEST_SUITE_SIZE aşılmamalı
        child1_suite = child1_suite[:self.max_test_suite_size]
        child2_suite = child2_suite[:self.max_test_suite_size]

        # En az 1 senaryo olmalı
        if not child1_suite:
            child1_suite = [self._create_test_scenario()]
        if not child2_suite:
            child2_suite = [self._create_test_scenario()]

        child1 = {"test_suite": copy.deepcopy(child1_suite), "fitness": 0.0}
        child2 = {"test_suite": copy.deepcopy(child2_suite), "fitness": 0.0}
        return child1, child2

    # ─────────────────────────────────────────────
    # MUTATE — Silme / Değiştirme / Ekleme
    # Tez Bölüm 3.5.4: her komut 1/|T| olasılıkla mutasyona uğrar
    # ─────────────────────────────────────────────
    def mutate(self, individual):
        """
        Her test senaryosundaki her komut için 1/|T| olasılıkla:
        - SİLME:      komutu sil
        - DEĞİŞTİRME: komutu yeni rastgele komutla değiştir
        - EKLEME:     komutun ardına yeni komut ekle
        """
        mutated_suite = []

        for scenario in individual["test_suite"]:
            total_len = len(scenario)          # |T|
            if total_len == 0:
                mutated_suite.append(scenario)
                continue

            constructor = next((stmt for stmt in scenario if stmt.get("type") == "constructor"), None)
            obj_var = constructor["var"] if constructor else self._object_name()
            mutation_prob = 1.0 / total_len    # tezdeki 1/|T| olasılığı
            new_scenario = []

            for stmt in scenario:
                if random.random() < mutation_prob:
                    action = random.choice(["delete", "replace", "insert"])

                    if action == "delete":
                        # Yapıcı komut silinmesin — nesne oluşturulmadan metot çağrılamaz
                        if stmt["type"] == "constructor":
                            new_scenario.append(stmt)
                        # else: atla (sil)

                    elif action == "replace":
                        if stmt["type"] == "constructor":
                            new_scenario.append(stmt)  # yapıcıyı koru
                        else:
                            stmt_type = self._choose_statement_type()
                            new_scenario.append(self._create_statement(stmt_type, obj_var))

                    elif action == "insert":
                        new_scenario.append(stmt)  # mevcut komutu koru
                        # Bloat kontrolü
                        if len(new_scenario) < self.max_statement_count:
                            stmt_type = self._choose_statement_type()
                            new_scenario.append(self._create_statement(stmt_type, obj_var))
                else:
                    new_scenario.append(stmt)

            # Senaryo tamamen boşaldıysa en az yapıcı komutu ekle
            if not new_scenario:
                new_scenario.append(self._constructor_statement(obj_var))

            new_scenario = self._ensure_method_call(new_scenario)

            mutated_suite.append(new_scenario)

        individual["test_suite"] = mutated_suite
        return individual

    def run(self, sut_class):
        # 1. Popülasyonu başlat
        population = self.initialize_population()

        # İlk fitness hesapla
        for ind in population:
            self.evaluate_fitness(ind, sut_class)

        best_overall = None
        stagnant_generations = 0
        best_fitness_seen = float("inf")
        current_mutation_rate = self.mutation_rate

        # 2. Nesiller boyunca evrim
        for gen in range(self.generations):
            # En iyi bireyi takip et
            population = sorted(population, key=lambda x: x["fitness"])
            current_best = population[0]

            if best_overall is None or current_best["fitness"] < best_overall["fitness"]:
                best_overall = copy.deepcopy(current_best)

            # Local minimum tespiti: belirli bir süre gelişme yoksa çeşitliliği artır.
            improvement = best_fitness_seen - current_best["fitness"]
            if improvement > 1e-6:
                best_fitness_seen = current_best["fitness"]
                stagnant_generations = 0
                current_mutation_rate = max(self.mutation_rate * 0.8, 0.05)
            else:
                stagnant_generations += 1

            if stagnant_generations >= 8:
                current_mutation_rate = min(0.6, current_mutation_rate * 1.5)

                # Random immigrants: en kötü yüzdeyi yeni bireylerle değiştir.
                immigrants_count = max(2, int(self.population_size * 0.2))
                for i in range(immigrants_count):
                    population[-(i + 1)] = self.create_individual()

                # Yeni bireylerin fitness'ını hesapla.
                for ind in population[-immigrants_count:]:
                    self.evaluate_fitness(ind, sut_class)

                # Archive reset'i kısmi yap: sıkışmada yeni coverage kombinasyonlarına alan aç.
                self.coverage_archive.clear()
                stagnant_generations = 0

            print(
                f"Generation {gen}: Best Fitness = {current_best['fitness']:.4f} "
                f"| MutRate={current_mutation_rate:.3f} | Stagnant={stagnant_generations}"
            )

            # 3. Parent seçimi (elit + tournament)
            elites, parents = self.select_parents(population)

            # 4. Yeni nesil oluştur
            new_population = elites.copy()

            # Crossover ile çocuk üret
            for parent1, parent2 in parents:
                child1, child2 = self.crossover(parent1, parent2)

                # Mutation uygula
                if random.random() < current_mutation_rate:
                    child1 = self.mutate(child1)
                if random.random() < current_mutation_rate:
                    child2 = self.mutate(child2)

                new_population.append(child1)
                if len(new_population) < self.population_size:
                    new_population.append(child2)

                if len(new_population) >= self.population_size:
                    break

            # 5. Fitness hesapla
            for ind in new_population:
                self.evaluate_fitness(ind, sut_class)

            population = new_population

        # 6. Final sonuç
        population = sorted(population, key=lambda x: x["fitness"])
        best = population[0]
        final_best = best_overall if best_overall is not None else best

        print("\n=== FINAL BEST ===")
        print(f"Fitness: {final_best['fitness']:.4f}")
        print(f"Test suite size: {len(final_best['test_suite'])}")

        return final_best
    
