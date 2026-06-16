#!/usr/bin/env python3
from pathlib import Path

import pandas as pd
import typer
from rich import print

NAMES = ("TAU0", "AOt", "AOr")
BASE = Path("serverclean").absolute()


def find_missing_all(dfs: list[pd.DataFrame]) -> pd.DataFrame | None:
    cols = dfs[0].columns
    records = []
    for df in dfs:
        df = df[cols]
        records.append(set(df.itertuples(name=None, index=False)))
    common = records[0]
    for r in records[1:]:
        common = common.intersection(r)
    common = list(common)
    if not common:
        return None
    return pd.DataFrame.from_records([dict(zip(cols, _)) for _ in common])


def find_missing_any(dfs: list[pd.DataFrame]) -> pd.DataFrame | None:
    cols = dfs[0].columns
    records = []
    for df in dfs:
        df = df[cols]
        records.append(set(df.itertuples(name=None, index=False)))
    common = records[0]
    for r in records[1:]:
        common = common.union(r)
    common = list(common)
    if not common:
        return None
    return pd.DataFrame.from_records([dict(zip(cols, _)) for _ in common])


def process(
    folder: Path, *, names=NAMES, remove_common=True, ignore_warcab=False
) -> bool:
    files = [folder / f"missingall_{_}.csv" for _ in names]
    files = [_ for _ in files if _.exists()]
    if len(files) < len(names):
        return False
    dfs = [pd.read_csv(f) for f in files]
    if ignore_warcab:
        dfs = [
            df.loc[
                (~df.strategy_name.str.contains("CAB"))
                & (~df.strategy_name.str.contains("WAR")),
                :,
            ]
            for df in dfs
        ]
    aodfs = [a for a, b in zip(dfs, names) if b.startswith("AO")]
    assert len(aodfs) == 2
    ao = find_missing_any(aodfs)
    if ao is not None and len(ao) > 0:
        ao.to_csv(folder / "missing_in_any_ao.csv", index=False)
        print(f"\tFound {len(ao)} missing AO")
        ao_tau: pd.DataFrame | None = find_missing_all(
            [ao] + [a for a, b in zip(dfs, names) if b.startswith("TAU")]
        )
        if ao_tau is not None and len(ao_tau) > 0:
            ao_tau.to_csv(folder / "missing_tau_and_ao.csv", index=False)
            print(f"\tFound {len(ao_tau)} failures common to TAU and either AOr or AOt")
    common: pd.DataFrame | None = find_missing_all(dfs)
    if common is None or len(common) == 0:
        return False
    print(f"\tFound {len(common)} common failures")
    if remove_common:
        for df, f in zip(dfs, files):
            length = len(df)
            df = (
                pd.merge(df, common, indicator=True, how="outer")
                .query('_merge=="left_only"')
                .drop("_merge", axis=1)
            )
            df.to_csv(f, index=False)
            print(f"\t{f.name}: {length} -> {len(df)}")
    common.to_csv(folder / "missed_by_everyone.csv", index=False)
    return True


def main(base: Path = BASE, remove_common: bool = True, ignore_warcab=True):
    folders = sorted([_ for _ in base.glob("*stats")])
    for folder in folders:
        print(f"Working on {folder}")
        process(folder, remove_common=remove_common, ignore_warcab=ignore_warcab)


if __name__ == "__main__":
    typer.run(main)
