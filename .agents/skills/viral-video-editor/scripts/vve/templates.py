"""Template registry, loading and validation (design files and dynamic content files)."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema

from . import env


class TemplateError(ValueError):
    """Design or content file is invalid (exit code 2)."""


def skill_templates_dir() -> Path:
    return env.skill_dir() / "templates"


def _load(path: str | Path) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise TemplateError(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise TemplateError(f"invalid JSON in {path}: {e}")
    if not isinstance(data, dict):
        raise TemplateError(f"{path}: top-level value must be an object")
    return data


def _validate(data: dict, schema: dict, what: str):
    try:
        jsonschema.validate(data, schema)
    except jsonschema.ValidationError as e:
        loc = "/".join(str(p) for p in e.absolute_path) or "(root)"
        raise TemplateError(f"{what}: schema violation at {loc}: {e.message}")


def load_design(path: str | Path) -> dict:
    design = _load(path)
    schema = _load(skill_templates_dir() / "schema.json")
    _validate(design, schema, f"design {path}")
    return design


def load_content(path: str | Path, design: dict) -> dict:
    content = _load(path)
    _validate(content, design["content_schema"], f"content {path} for template {design['id']}")
    return content


def get_renderer(design: dict):
    from . import renderers  # noqa: F401  (registers renderers)
    name = design["rendering"]["renderer"]
    cls = renderers.REGISTRY.get(name)
    if cls is None:
        raise TemplateError(f"template {design['id']} names renderer '{name}' which is not implemented")
    return cls


def list_templates(templates_dir: Path | None = None) -> list[dict]:
    """All design files under templates/ (validated), sorted by id."""
    out = []
    for p in sorted((templates_dir or skill_templates_dir()).rglob("*.json")):
        if p.name in ("schema.json", "index.json") or ".content." in p.name:
            continue
        try:
            d = load_design(p)
        except TemplateError as e:
            raise TemplateError(str(e)) from None
        d["_path"] = str(p)
        out.append(d)
    return out
