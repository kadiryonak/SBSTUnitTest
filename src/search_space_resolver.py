from models import CLASS_META, ClassMeta, build_class_meta_from_source


def _normalize_weights(methods, base_weights):
    if not methods:
        return {}

    names = [m["name"] for m in methods]
    weights = {name: float(base_weights.get(name, 0.0)) for name in names}
    total = sum(weights.values())
    if total <= 0:
        uniform = 1.0 / len(names)
        return {name: uniform for name in names}
    return {name: weights[name] / total for name in names}


def _filter_methods(methods, target_method):
    if not target_method:
        return methods
    filtered = [m for m in methods if m["name"] == target_method]
    if not filtered:
        raise ValueError(f"Method not found in search space: {target_method}")
    return filtered


def resolve_class_meta(sut_file, class_name=None, method_name=None):
    dynamic_meta = build_class_meta_from_source(
        sut_file,
        class_name=class_name,
        target_method=None,
    )

    methods = _filter_methods(dynamic_meta.methods, method_name)
    method_weights = _normalize_weights(methods, CLASS_META.method_weights)

    # Keep global/default search-space policy, but adapt methods/fields from target SUT.
    return ClassMeta(
        class_name=dynamic_meta.class_name,
        constructor=dynamic_meta.constructor,
        methods=methods,
        fields=dynamic_meta.fields,
        object_names=CLASS_META.object_names,
        var_names=CLASS_META.var_names,
        return_names=CLASS_META.return_names,
        statement_weights=CLASS_META.statement_weights,
        method_weights=method_weights,
    )
