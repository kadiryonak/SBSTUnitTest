import argparse
from pathlib import Path

from algorithms.geneticalgorithm import GeneticAlgorithm
from models import load_sut_class
from search_space_resolver import resolve_class_meta


def build_parser():
    parser = argparse.ArgumentParser(description="Coverage-guided GA test generation")
    parser.add_argument("--sut-file", default=str(Path(__file__).resolve().parents[1] / "calculator.py"))
    parser.add_argument("--class-name", default=None)
    parser.add_argument("--method", default=None)
    parser.add_argument("--population-size", type=int, default=80)
    parser.add_argument("--generations", type=int, default=40)
    parser.add_argument("--mutation-rate", type=float, default=0.1)
    parser.add_argument("--max-test-suite-size", type=int, default=15)
    parser.add_argument("--max-statement-count", type=int, default=30)
    parser.add_argument("--tournament-size", type=int, default=4)
    parser.add_argument("--elite-count", type=int, default=4)
    return parser


def run_generation(args):
    sut_path = Path(args.sut_file).resolve()
    sut_class = load_sut_class(str(sut_path), class_name=args.class_name)
    class_meta = resolve_class_meta(
        str(sut_path),
        class_name=args.class_name,
        method_name=args.method,
    )

    ga = GeneticAlgorithm(
        population_size=args.population_size,
        generations=args.generations,
        mutation_rate=args.mutation_rate,
        max_test_suite_size=args.max_test_suite_size,
        max_statement_count=args.max_statement_count,
        tournament_size=args.tournament_size,
        elite_count=args.elite_count,
        class_meta=class_meta,
    )

    best = ga.run(sut_class)
    generated = ga.render_pytest(
        best,
        class_name=sut_class.__name__,
        module_name=sut_path.stem,
    )

    suffix = f"_{args.method}" if args.method else ""
    output_dir = Path(__file__).resolve().parents[1] / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f"{sut_path.stem}{suffix}_test.py"
    output_file.write_text(generated, encoding="utf-8")

    return {
        "output_file": output_file,
        "generated": generated,
        "best": best,
        "class_name": sut_class.__name__,
        "module_name": sut_path.stem,
    }


def main():
    parser = build_parser()
    args = parser.parse_args()
    result = run_generation(args)

    print("\n=== GENERATED PYTEST ===\n")
    generated = result["generated"]
    print(generated)
    print(f"\nSaved to {result['output_file']}")


if __name__ == "__main__":
    main()

