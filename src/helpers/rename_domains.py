import shutil
from pathlib import Path

import typer
from rich import print
from utils import DOMAIN_NAME_MAP


def main(
    base: Path,
    dry: bool = False,
) -> None:
    dirs = [_ for _ in base.rglob("*") if _.is_dir()]
    for f in dirs:
        if f.name not in DOMAIN_NAME_MAP.keys():
            continue
        dst = f.parent / DOMAIN_NAME_MAP[f.name]
        if dry:
            print(f"{f} => {dst.name}")
            continue
        shutil.move(f, dst)


if __name__ == "__main__":
    typer.run(main)
