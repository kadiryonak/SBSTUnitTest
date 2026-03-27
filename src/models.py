
import ast
import importlib.util
import inspect
import textwrap
from pathlib import Path


class ClassMeta:
    def __init__(self, class_name, constructor, methods, fields,
                 object_names, var_names, return_names,
                 statement_weights=None, method_weights=None):
        self.class_name = class_name
        self.constructor = constructor
        self.methods = methods
        self.fields = fields
        self.object_names = object_names
        self.var_names = var_names
        self.return_names = return_names
        self.statement_weights = statement_weights or {
            "primitive": 0.10,
            "method": 0.75,
            "field": 0.05,
            "assignment": 0.10,
        }
        self.method_weights = method_weights or {}


def _load_module_from_path(module_path):
    module_path = Path(module_path).resolve()
    module_name = f"sut_module_{module_path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, str(module_path))
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load module from path: {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_sut_class(module_path, class_name=None):
    resolved_path = str(Path(module_path).resolve())
    module = _load_module_from_path(resolved_path)
    if class_name:
        sut_class = getattr(module, class_name, None)
        if sut_class is None:
            raise ValueError(f"Class not found: {class_name}")
        setattr(sut_class, "__source_file__", resolved_path)
        return sut_class

    classes = [
        obj for _, obj in inspect.getmembers(module, inspect.isclass)
        if obj.__module__ == module.__name__
    ]
    if not classes:
        raise ValueError("No class found in module")
    sut_class = classes[0]
    setattr(sut_class, "__source_file__", resolved_path)
    return sut_class


def _annotation_to_dtype(annotation):
    if annotation is inspect._empty:
        return "int"
    if annotation is int:
        return "int"
    if annotation is float:
        return "float"
    if annotation is bool:
        return "bool"
    if annotation is str:
        return "string"
    return "int"


def _extract_fields_from_init(sut_class):
    fields = set()
    try:
        init_source = textwrap.dedent(inspect.getsource(sut_class.__init__))
        tree = ast.parse(init_source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if (
                        isinstance(target, ast.Attribute)
                        and isinstance(target.value, ast.Name)
                        and target.value.id == "self"
                    ):
                        fields.add(target.attr)
    except Exception:
        pass
    return sorted(fields)


def build_class_meta_from_source(
    module_path,
    class_name=None,
    target_method=None,
):
    sut_class = load_sut_class(module_path, class_name=class_name)

    methods = []
    for method_name, fn in inspect.getmembers(sut_class, inspect.isfunction):
        if method_name.startswith("_"):
            continue
        if target_method and method_name != target_method:
            continue

        signature = inspect.signature(fn)
        params = []
        for param in signature.parameters.values():
            if param.name == "self":
                continue
            params.append(_annotation_to_dtype(param.annotation))

        return_dtype = _annotation_to_dtype(signature.return_annotation)
        methods.append({"name": method_name, "params": params, "return": return_dtype})

    if not methods:
        raise ValueError("No public methods found for search space generation")

    fields = _extract_fields_from_init(sut_class)
    if not fields:
        fields = ["result"]

    method_weights = {m["name"]: 1.0 / len(methods) for m in methods}

    return ClassMeta(
        class_name=sut_class.__name__,
        constructor={"name": sut_class.__name__, "params": []},
        methods=methods,
        fields=fields,
        object_names=["obj", "sut", "target"],
        var_names=["v", "tmp", "x", "y", "arg"],
        return_names=["r", "res", "out", "actual"],
        statement_weights={
            "primitive": 0.10,
            "method": 0.75,
            "field": 0.05,
            "assignment": 0.10,
        },
        method_weights=method_weights,
    )


CLASS_META = ClassMeta(
    class_name="Calculator",
    constructor={"name": "Calculator", "params": []},
    methods=[
        {"name": "add", "params": ["int"], "return": "int"},
        {"name": "subtract", "params": ["int"], "return": "int"},
        {"name": "multiply", "params": ["int"], "return": "int"},
        {"name": "divide", "params": ["float"], "return": "float"},
        {"name": "clear", "params": [], "return": "int"},
        {"name": "adjust_with_threshold", "params": ["int", "int"], "return": "int"},
        {"name": "guarded_divide", "params": ["float", "float", "bool"], "return": "float"},
        {"name": "apply_window", "params": ["int", "int", "int"], "return": "int"},
    ],
    fields=["result"],
    object_names=["obj"],
    var_names=["v", "tmp", "x", "y"],
    return_names=["r", "res", "out"],
    statement_weights={
        "primitive": 0.10,
        "method": 0.75,
        "field": 0.10,
        "assignment": 0.05,
    },
    method_weights={
        "add": 0.14,
        "subtract": 0.12,
        "multiply": 0.12,
        "divide": 0.16,
        "clear": 0.08,
        "adjust_with_threshold": 0.14,
        "guarded_divide": 0.14,
        "apply_window": 0.10,
    },
)