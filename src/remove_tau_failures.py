import warnings
from pathlib import Path

import pandas as pd
import typer
from figutils import VALID_DATASETS, VALID_DATASETS_ORDERED
from helpers.utils import DTYPES, TAUNATIVE
from pandas.errors import DtypeWarning, SettingWithCopyWarning
from rich import print

pd.set_option("display.max_columns", None)
pd.set_option("display.precision", 3)

warnings.filterwarnings("ignore", category=DtypeWarning)
warnings.filterwarnings("ignore", category=SettingWithCopyWarning)
warnings.filterwarnings("ignore", category=UserWarning)

BASE = Path(__file__).parent.parent.absolute()


def update_categories(data):
    for k in data.columns:
        if data[k].dtype != "category":
            continue
        data[k] = data[k].cat.remove_unused_categories()
    return data


def process(
    dataset: str = "all",
    mixed: bool = False,
    pure: bool = False,
    dry_run: bool = False,
    base: Path = BASE,
    verbose: bool = False,
    years: list[int] = [],
):
    if dataset not in VALID_DATASETS:
        print(
            f"{dataset} is not a valid dataset: Valid values are: all, any of {VALID_DATASETS}"
        )
    filename = (
        f"serverclean/{dataset}/{dataset}.csv"
        if dataset.startswith("final")
        else f"serverclean/y{dataset}/y{dataset}.csv"
    )
    file_path = base / filename
    data = pd.read_csv(file_path, dtype=DTYPES)
    is_tau_native = data.first_strategy_name.isin(
        TAUNATIVE
    ) & data.second_strategy_name.isin(TAUNATIVE)
    is_tau_mixed = data.first_strategy_name.isin(
        TAUNATIVE
    ) | data.second_strategy_name.isin(TAUNATIVE)
    is_tau_pure = is_tau_native & (
        data.first_strategy_name == data.second_strategy_name
    )
    if pure:
        cond = is_tau_pure
    elif mixed:
        cond = is_tau_mixed
    else:
        cond = is_tau_native
    cond_name = "mixed" if mixed else ("native" if not pure else "pure")
    if years:
        if verbose:
            print(f"[blue]Working only for years {years}[/blue]")
        cond = cond & (data.year.isin(years))
    x = data.loc[cond, :]
    y = data.loc[~cond, :]
    assert len(x) + len(y) == len(data)
    if verbose:
        print(
            f"{dataset}: Found {len(data)} records of which {len(x)} are TAU {cond_name} and {len(y)} are not TAU {cond_name}"
        )
    n_x = len(x)
    ok = data.succeeded & (~data.agreement.isna())
    z = x.loc[~ok, :]
    x = x.loc[ok, :]
    if n_x == len(x):
        if verbose:
            print(f"\t[green]{dataset} is OK[/green]")
        return
    print(
        f"{dataset}: Found {len(data)} records of which {len(x)} are TAU {cond_name} and {len(y)} are not TAU {cond_name}"
    )
    z = update_categories(z)
    print(
        f"\t[red]{dataset}: {'Removed' if not dry_run else 'Will Remove'} {n_x - len(x)} TAU records keeping {len(x)}[/red]\n"
        f"\tDomains: {z.domain_name.astype(str).unique()}\n"
        f"\tStrategies: {z.strategy_name.astype(str).unique()}\n"
        f"\tYears: {z.year.astype(str).unique()}"
    )
    if verbose:
        print(
            z[
                [
                    "domain_name",
                    "strategy_name",
                    "n_outcomes",
                    "year",
                    # "first_strategy_name",
                    # "second_strategy_name",
                    "f0",
                    "f1",
                ]
            ]
        )
    if dry_run:
        return
    x = update_categories(x)
    y = update_categories(y)
    data = pd.concat((x, y), ignore_index=True)
    try:
        data.to_csv(file_path, index=False)
    except Exception as e:
        print(f"[red]Failed[/red] on {file_path}: {e}")


def main(
    dataset: str = "all",
    mixed: bool = False,
    pure: bool = True,
    dry_run: bool = False,
    verbose: bool = False,
    years: str = "",
):
    if dataset not in VALID_DATASETS and dataset != "all":
        print(
            f"{dataset} is not a valid dataset: Valid values are: all, any of {VALID_DATASETS}"
        )
    params = dict(
        mixed=mixed,
        dry_run=dry_run,
        verbose=verbose,
        pure=pure,
        years=[int(_) for _ in years.split(";")],
    )
    if dataset == "all":
        for d in VALID_DATASETS_ORDERED:
            if verbose:
                print(f"Working for dataset {d}")
            process(dataset=d, **params)
        return
    process(dataset=dataset, **params)


if __name__ == "__main__":
    typer.run(main)
