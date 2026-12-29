"""``specs upgrade`` removes a project's ``memory/product/catalog.json``.

size: MEDIUM — the real CLI verb over a scaffolded tree.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from dadaia_workspace.cli.main import app
from dadaia_workspace.features.specs.canon import scaffold
from tests.helpers.oslib import write_text


def test_specs_upgrade_removes_the_catalog_and_reruns_clean(tmp_path: Path) -> None:
    specs = tmp_path / "proj" / "specs"
    scaffold(specs, project_name="proj")
    catalog = specs / "memory" / "product" / "catalog.json"
    write_text(catalog, '{"features": []}\n')
    argv = ["specs", "upgrade", "--specs-dir", str(specs)]

    dry = CliRunner().invoke(app, [*argv, "--dry-run"])

    assert dry.exit_code == 0, dry.output
    assert catalog.exists()
    first = CliRunner().invoke(app, argv)

    assert first.exit_code == 0, first.output
    assert not catalog.exists()
    second = CliRunner().invoke(app, argv)
    assert second.exit_code == 0, second.output
    assert "catalog" not in second.output
