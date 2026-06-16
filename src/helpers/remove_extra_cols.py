#!/usr/bin/env python

import pandas as pd
from utils import ALLCOLS
from pathlib import Path
from rich import print
from rich.progress import track

import typer


def main(
    base: Path = Path(__file__).parent.parent.parent / "server",
    dry_run: bool = False,
    reorder_cols: bool = False,
    verbose: bool = True,
):
    files = []
    if base.is_file():
        files = [base]
    else:
        files = list(base.glob("**/*.csv"))
    if verbose:
        print(f"Found {len(files)} files")
    for f in track(files):
        if verbose:
            print(f"Processing {f}")
        data = pd.read_csv(f)

        badcols = set(["index"] + [f"level_{i}" for i in range(10)])
        cols_ = set(data.columns).difference(set(badcols))
        extracols = cols_.difference(set(ALLCOLS))
        missingcols = set(ALLCOLS).difference(set(cols_))
        all_found_cols = ALLCOLS
        if extracols:
            print(
                f"[magenta]Found the following extra columns[/magenta] Will remove them: {extracols}"
            )
        if missingcols:
            print(
                f"[red]Found the following missing columns[/red] Ignoring them: {missingcols}"
            )
            all_found_cols = [_ for _ in ALLCOLS if _ not in missingcols]
        if dry_run or (not extracols and not missingcols and not reorder_cols):
            continue
        data = data[all_found_cols]
        data.to_csv(f, index=False)


if __name__ == "__main__":
    typer.run(main)
