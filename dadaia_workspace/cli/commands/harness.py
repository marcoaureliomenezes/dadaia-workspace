"""dadaia harness subcommands — the roster of record for agent runtimes.

`harness add <name>` is the ONE way a harness enters a workspace after `init`:
it stages, projects that record's set, and registers the name in
`.dadaia/states/harness_profile.json` through `JsonHarnessProfileStore.write`,
the single writer. `harness remove <name>` takes the name out and runs the whole
install, whose ledger prune deletes that harness's files. `public install` reads that
roster instead of a flag — there is no `--target` and no second roster.
"""

from pathlib import Path

import typer
from rich.console import Console

from dadaia_workspace import container
from dadaia_workspace.cli._fail import fail
from dadaia_workspace.core import platform
from dadaia_workspace.core.cli_line import cli_words
from dadaia_workspace.core.harness_registry import HARNESS_RECORDS, L1_ENTRY_HARNESSES
from dadaia_workspace.core.models.harness_profile import HarnessProfile
from dadaia_workspace.core.workspace_resolver import resolve_workspace_root
from dadaia_workspace.features.spec_context import sweep
from dadaia_workspace.infrastructure.json_harness_profile_store import JsonHarnessProfileStore
from dadaia_workspace.infrastructure.runtime_config import kimi_code_home

app = typer.Typer(help="Register and inspect the workspace's agent runtimes (harnesses).")
console = Console()


@app.command("add")
def add(name: str = typer.Argument(..., help=f"One of: {', '.join(L1_ENTRY_HARNESSES)}")) -> None:
    """Register a harness and project its runtime set into this workspace.

    Stages the packaged assets, installs the named record's projection, then appends
    the name to the harness profile. Idempotent: re-adding a registered harness
    re-projects the same bytes and leaves the profile untouched.
    """
    _require_registered(name)
    workspace_root = resolve_workspace_root()
    svc = container.build_public_service()
    installed = svc.install(workspace_root, harness=name)

    states_dir = container.states_dir(workspace_root)
    store = JsonHarnessProfileStore()
    registered = store.resolve(states_dir, workspace_root).harnesses
    store.write(states_dir, HarnessProfile.of(_with(registered, name)))

    console.print(f"[green]✓[/green] {name} registered — {len(installed)} asset(s) projected:")
    for item in installed:
        console.print(f"  {item}", markup=False)


@app.command("remove")
def remove(
    name: str = typer.Argument(..., help=f"One of: {', '.join(L1_ENTRY_HARNESSES)}"),
) -> None:
    """Take a harness out of this workspace.

    Drops the name from the harness profile, then runs the whole install, which deletes
    the files it recorded for that harness and keeps every edited or operator file. The
    last harness is refused. Re-running finishes a removal cut short.
    """
    _require_registered(name)
    workspace_root = resolve_workspace_root()
    states_dir = container.states_dir(workspace_root)
    store = JsonHarnessProfileStore()
    registered = store.resolve(states_dir, workspace_root).harnesses
    if name in registered:
        kept = tuple(h for h in registered if h != name)
        if not kept:
            add_line = platform.inline(*cli_words(workspace_root, "harness", "add"))
            again = platform.inline(*cli_words(workspace_root, "harness", "remove", name))
            act = f"add the harness that stays with `{add_line} <name>`, then run `{again}`"
            fail(f"{name} is the only harness of this workspace", platform.act("agent", act))
        store.write(states_dir, HarnessProfile.of(kept))
    installed = container.build_public_service().install(workspace_root)

    console.print(f"[green]✓[/green] {name} removed")
    for item in installed:
        if item.startswith(("[prune]", "[warn]")):
            console.print(item, markup=False, soft_wrap=True)
    directory = HARNESS_RECORDS[name].directory
    line = (
        f"kept: {kimi_code_home()} (the user's home, shared by every workspace)"
        if directory is None
        else _drop_empty_folder(workspace_root / directory)
    )
    if line:
        console.print(line, markup=False, soft_wrap=True)


@app.command("list")
def list_harnesses(
    as_json: bool = typer.Option(False, "--json", help="Emit the roster as JSON."),
) -> None:
    """Show the harnesses registered in this workspace's profile.

    The profile is the roster of record: `public install` and `public doctor` both
    scope to exactly these names.
    """
    workspace_root = resolve_workspace_root()
    harnesses = JsonHarnessProfileStore().resolve(
        container.states_dir(workspace_root), workspace_root
    )
    if as_json:
        import json

        console.print_json(json.dumps({"harnesses": list(harnesses.harnesses)}))
        return
    for harness in harnesses.harnesses:
        console.print(harness, markup=False)


def _require_registered(name: str) -> None:
    if name not in HARNESS_RECORDS:
        raise typer.BadParameter(
            f"unknown harness {name!r}; registered harnesses: {', '.join(L1_ENTRY_HARNESSES)}",
            param_hint="HARNESS",
        )


def _drop_empty_folder(folder: Path) -> str:
    """Delete *folder* when no file or link remains in it; else the line naming what does."""
    if not folder.is_dir():
        return ""
    if platform.is_link(folder):
        return f"{folder.name}/ stays, it is a link"
    left = sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if platform.is_link(path) or not path.is_dir()
    )
    if left:
        return f"{folder.name}/ stays, it holds: {', '.join(left)}"
    failure = sweep.rmtree(folder)
    if failure:
        return f"{folder.name}/ stays, it could not be removed: {failure.strerror or failure}"
    return ""


def _with(registered: tuple[str, ...], name: str) -> tuple[str, ...]:
    """*registered* plus *name*, in canonical registry order."""
    merged = set(registered) | {name}
    return tuple(h for h in L1_ENTRY_HARNESSES if h in merged) + tuple(
        sorted(merged - set(L1_ENTRY_HARNESSES))
    )
