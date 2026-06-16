#!/usr/bin/env python3
from pathlib import Path
from shutil import move, rmtree

import typer
from rich import print


def allchildren(parent: Path):
    return sorted([_ for _ in parent.glob("*")])


def child_folders(parent: Path):
    return sorted([_ for _ in parent.glob("*") if _.is_dir()])


def child_files(parent: Path):
    return sorted(
        [
            _
            for _ in parent.glob("*")
            if _.is_file() and _.name not in ("_info.txt", ".DS_Store")
        ]
    )


def moveup(folder: Path):
    if not folder.exists():
        return
    if folder.is_dir():
        for child in allchildren(folder):
            moveup(child)
        if len(child_folders(folder)) + len(child_files(folder)) == 0:
            rmtree(folder)
    dst = folder.parent.parent / folder.name
    if not dst.exists():
        move(folder, dst)
    # if dst.exists():
    # else:
    #     move(folder, folder.parent.parent / folder.name)


def squeeze(folder: Path, note: list[str], has_siblings: bool, base: Path) -> list[str]:
    if not folder.exists():
        return note
    print(f"Processing {folder.relative_to(base)}")
    folder = folder.absolute()
    children = child_folders(folder)
    for folder in children:
        try:
            note = squeeze(folder, note, len(children) > 1, base)
        except Exception:
            pass

    if has_siblings:
        return note
    files = child_files(folder)
    print(
        f"[green]Squeezing {folder.relative_to(base)} ({has_siblings=}) with {len(children)=}, {len(files)=}[/green]"
    )
    note.append(f"{folder.relative_to(base)}\n")
    moveup(folder)
    # if folder.name == folder.parent.name:
    #     for child in children:
    #         moveup(child)
    # else:
    #     moveup(folder)
    # child = children[0]
    # newname = folder
    # if child.name == folder.name:
    #     newname = folder.parent / f"{folder.name}{random.randint(10_000, 100_000)}"
    #     move(folder, newname)
    #     child = newname / child.name
    # move(child, child.parent.parent / child.name)
    # remaining = list(newname.glob("*"))
    # assert len(remaining) == 0, f"[red]Found {[_.name  for _ in remaining]} inside {folder}[/red]"
    # rmtree(newname)
    return note


def remove_empty(folder: Path):
    # print(f"Processing {folder}")
    children = list(folder.glob("*"))
    for f in children:
        if not f.is_dir():
            continue
        remove_empty(f)
    children = [_ for _ in folder.glob("*") if _.name != ".DS_Store"]
    nf = len(children)
    # print(f"\tChecking {folder}: {nf}")
    # print(f"\t{[_.name for _ in children]}")
    if nf == 0:
        # print(f"\tRemoving {folder}")
        rmtree(folder)


def main(base: Path):
    base = base.absolute()
    nfiles = 0
    for ext in ("pdf", "png"):
        nfiles += len([_ for _ in base.glob(f"**/*.{ext}")])
    print(f"Will start processing with {nfiles} files")
    note = squeeze(base, [], True, base)
    if note:
        with open(base / "_info.txt", "a") as f:
            f.writelines(note)
    nfilesnew = 0
    for ext in ("pdf", "png"):
        nfilesnew += len([_ for _ in base.glob(f"**/*.{ext}")])
    remove_empty(base)
    if nfilesnew != nfiles:
        print(
            f"[red]Started with {nfiles} files but ended up with {nfilesnew} files[/red]"
        )
    else:
        print(f"[green]Done processing with {nfiles} files[/green]")


if __name__ == "__main__":
    typer.run(main)
