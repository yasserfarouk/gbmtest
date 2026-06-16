#!/usr/bin/env python3
"""Removes all runs of a given set of strategies results."""

from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count
from pathlib import Path
from typing import Sequence

import pandas as pd
import typer
from rich import print
from rich.progress import track
from utils import DTYPES


def process(
    src: Path,
    dst: Path,
    strategies: Sequence[str],
    dryrun: bool = False,
):
    """Removes all runs that of given strategies."""
    data = pd.read_csv(src, dtype=DTYPES)  # type: ignore
    if data is None:
        print(f"[red]Failed to read {src}[/red]")
    n = len(data)
    data = data.loc[
        (~data["first_strategy_name"].isin(strategies))
        & (~data["second_strategy_name"].isin(strategies)),
        :,
    ]
    m = len(data)
    print(
        f"Will remove {n - m } of {n} records keeping {m} records ({(n-m)/m:4.2%} removed)"
    )
    if dryrun:
        remaining = set(data["first_strategy_name"].unique()).union(
            set(data["second_strategy_name"].unique())
        )
        print(f"Remaining strategies: {remaining}")
        return
    data.to_csv(dst, index=False)


def main(
    src: Path,
    dst: Path,
    strategy: list[str] = [],
    dryrun: bool = False,
    max_cores: int = 0,
):
    print(f"Will remove the following strategies {strategy}")
    src, dst = src.absolute(), dst.absolute()
    if src.is_dir():
        paths = [_.absolute() for _ in src.glob("**/*.csv")]
        dsts = [dst / _.relative_to(src) for _ in paths]
    else:
        paths = [src.absolute()]
        dsts = [dst.absolute()]

    futures = []
    if max_cores < 0 or len(paths) == 1:
        for s, d in track(zip(paths, dsts), total=len(paths)):
            process(s, d, strategy, dryrun)
    else:
        cpus = min(cpu_count(), max_cores) if max_cores else cpu_count()
        with ProcessPoolExecutor(max_workers=cpus) as pool:
            for s, d in track(zip(paths, dsts), total=len(paths)):
                futures.append(pool.submit(process, s, d, strategy, dryrun))
            for f in track(as_completed(futures), total=len(futures)):
                f.result()


if __name__ == "__main__":
    typer.run(main)
