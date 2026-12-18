from __future__ import annotations

import importlib
from typing import Any, Callable

from apps.configs.exceptions import ModuleProbeResolutionError


def resolve_dotted_path(dotted_path: str) -> Any:
    if not dotted_path or not isinstance(dotted_path, str):
        raise ModuleProbeResolutionError("Probe path must be a non-empty string.")
    if ":" in dotted_path:
        module_path, attr = dotted_path.split(":", 1)
        if not module_path or not attr:
            raise ModuleProbeResolutionError(f"Invalid probe path: {dotted_path}.")
        try:
            module = importlib.import_module(module_path)
        except Exception as exc:
            raise ModuleProbeResolutionError(f"Cannot import '{module_path}': {exc}.") from exc
        target = module
        for part in attr.split("."):
            if not hasattr(target, part):
                raise ModuleProbeResolutionError(f"Attribute '{part}' not found in '{module_path}'.")
            target = getattr(target, part)
        return target
    parts = dotted_path.split(".")
    if len(parts) < 2:
        raise ModuleProbeResolutionError(f"Probe path '{dotted_path}' must be dotted.")
    module_path = ".".join(parts[:-1])
    attr = parts[-1]
    try:
        module = importlib.import_module(module_path)
    except Exception as exc:
        raise ModuleProbeResolutionError(f"Cannot import '{module_path}': {exc}.") from exc
    if not hasattr(module, attr):
        raise ModuleProbeResolutionError(f"Attribute '{attr}' not found in '{module_path}'.")
    return getattr(module, attr)


def resolve_probe_callable(dotted_path: str) -> Callable[..., Any]:
    target = resolve_dotted_path(dotted_path)
    if not callable(target):
        raise ModuleProbeResolutionError(f"Probe target '{dotted_path}' is not callable.")
    return target


def probe_exists(dotted_path: str) -> bool:
    try:
        resolve_dotted_path(dotted_path)
    except ModuleProbeResolutionError:
        return False
    return True


def execute_probe(dotted_path: str, *args: Any, **kwargs: Any) -> Any:
    probe = resolve_probe_callable(dotted_path)
    return probe(*args, **kwargs)