"""The factory never imports the eval harness (or Harbor). Evals may import the factory."""

import ast
from pathlib import Path

FACTORY = Path(__file__).resolve().parents[1] / "src" / "harness_lab"
FORBIDDEN = ("harness_lab_evals", "harbor")


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            mods.add(node.module)
    return mods


def test_factory_does_not_import_evals():
    offenders = {
        str(p.relative_to(FACTORY)): sorted(m for m in imported_modules(p)
                                            if m.split(".")[0] in FORBIDDEN)
        for p in FACTORY.rglob("*.py")
    }
    assert not {k: v for k, v in offenders.items() if v}, (
        "harness_lab must not import the eval harness; move this code to "
        f"src/harness_lab_evals/: {offenders}"
    )
