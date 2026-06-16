import shutil
from pathlib import Path

import typer
from rich import print


def copy_dir_tree(src_path: Path, dst_path: Path, verbose=False) -> int:
    # if verbose:
    #     print(f"\tCopying {src_path} -> {dst_path}")
    changes = 0
    children = [_ for _ in src_path.glob("*")]
    for src_child_path in children:
        # dst_child_path = Path(str(src_child_path).replace(str(src_path), str(dst_path)))
        dst_child_path = src_child_path.parent.parent / src_child_path.name
        dst_child_path.parent.mkdir(exist_ok=True, parents=True)
        shutil.move(src_child_path, dst_child_path)
        # if src_child_path.is_dir():
        #     # if verbose:
        #     #     print(f"\t\tMaking {dst_child_path}")
        #     dst_child_path.mkdir(parents=True, exist_ok=True)
        #     copy_dir_tree(src_child_path, dst_child_path, verbose=verbose)
        # else:
        #     changes += 1
        #     # if verbose:
        #     #     print(f"\t\t{src_child_path} => {dst_child_path}")
        #     dst_child_path.parent.mkdir(exist_ok=True, parents=True)
        #     # shutil.copy2(src_child_path, dst_child_path)
    return changes


def clean(root: Path, verbose: bool = False):
    root = root.absolute()
    changes = 0
    if verbose:
        print("\tRemoving all empty directories")
    n_removed = 0
    for path in Path(root).rglob("*"):
        if not path.is_dir():
            continue
        if not any(path.iterdir()):
            if verbose:
                print(f"{path} is empty, deleting it")
            path.rmdir()
            n_removed += 1
            assert not path.exists(), f"Failed to remove {path}"
    if n_removed:
        print(f"\tRemoved {n_removed} empty directories")
    if verbose:
        print("\tCollapsing ...")
    dirs = []
    for path in Path(root).rglob("*"):
        if not path.is_dir():
            continue
        siblings = list(_ for _ in path.parent.glob("*") if _.is_dir())
        # Check if directory has no siblings
        if not (len(siblings) == 1 and siblings[0] == path):
            # print(f"{path} has {len(siblings)} siblings")
            continue
        dirs.append(path)
    dirs = [Path(_) for _ in sorted([str(_) for _ in dirs], key=lambda x: -len(x))]
    if verbose:
        print(f"\tDirectories to collapse:\n{dirs}")
    else:
        print(f"\tDirectories to collapse: {len(dirs)}")
    for path in dirs:
        if verbose:
            print(f"\t\tCollapsing {path}")
        dst_path = Path(str(path).replace(str(path.parent), str(path.parent.parent)))
        # make sure I have no child with the same name as me
        if (path / path.name).exists():
            shutil.move(path / path.name, path / f"{path.stem}_1{path.suffix}")
        n = copy_dir_tree(path, dst_path, verbose=verbose)
        changes += n
        try:
            path.rmdir()
        except Exception:
            print(
                f"Failed to delete directory {path} because it contains the "
                f"following children\n{[_ for _ in path.glob('*')]}"
            )
        # shutil.rmtree(path)
    return changes


def main(root: Path, verbose: bool = False):
    i = 0
    files = len([_ for _ in root.rglob("*") if _.is_file()])
    dirs = len([_ for _ in root.rglob("*") if _.is_dir()])
    print(f"Started with {files} files and {dirs} directories")
    while clean(root, verbose) > 0:
        print("Iteration {i}")
        i += 1
        if i > 100:
            print(f"[red]Failed at iteration {i}[/red]")
            break
        continue
    else:
        print("[green]DONE[/green]")
    # print("[green]DONE[/green]")
    files2 = len([_ for _ in root.rglob("*") if _.is_file()])
    dirs2 = len([_ for _ in root.rglob("*") if _.is_dir()])
    print(f"Ended with {files2} (of {files}) files and {dirs2} (of {dirs}) directories")


if __name__ == "__main__":
    typer.run(main)
