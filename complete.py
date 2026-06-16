#!/usr/bin/env python3
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import cpu_count
from pathlib import Path
from random import shuffle
from sys import maxsize
from typing import Any

import pandas as pd
import typer
from rich import print
from rich.progress import track
from src.helpers.utils import SCENARIOS_FOLDER, TAUNATIVE


def collect(
    src: Path,
    ignore: str = None,  # type: ignore
    output: str = "",
    include: list[str] = [],
    exclude: list[str] = [],
    outcomelimit: int = maxsize,
    verbose: bool = False,
    randomize: bool = True,
    year: int = -1,
    ignore_adapters: bool = False,
    ignore_at_output: bool = True,
    ignore_at_source: bool = True,
) -> list[dict[str, Any]]:
    if year < 0:
        pname = src.parent.name
        if pname.startswith("y") and pname.endswith("stats"):
            try:
                year = int(pname[1 : -len("stats")])
            except Exception:
                pass
    src = src.absolute()
    if not output:
        output = src.parent.name.replace("stats", "") + ".csv"
    ignore_path = None
    if ignore is None:
        ignore_path = src.parent.parent / src.parent.name.replace("stats", "")
        ignore_path /= f"{ignore_path.name}.csv"
    if not ignore_path:
        ignore_path = Path(ignore).absolute()
    is_tau = src.stem.endswith("TAU0")
    is_aor = src.stem.endswith("AOr")
    is_aot = src.stem.endswith("AOt")
    data = pd.read_csv(src)
    if include:
        cond = data.strategy_name.str.contains(include[0])
        for x in include[1:]:
            cond |= data.strategy_name.str.contains(x)
        data = data.loc[cond, :]
    if exclude:
        cond = ~data.strategy_name.str.contains(exclude[0])
        for x in exclude[1:]:
            cond &= ~data.strategy_name.str.contains(x)
        data = data.loc[cond, :]
    records = data.to_dict("records")
    if ignore_adapters and is_tau:
        records = [
            r
            for r in records
            if all(_ in TAUNATIVE for _ in r["strategy_name"].split("-"))
        ]
    to_keep = []
    scenarios_folder = SCENARIOS_FOLDER
    if year > 0:
        scenarios_folder /= f"y{year}"

    def n_outcomes(domain_name: str):
        folders = [
            _ for _ in Path(scenarios_folder).rglob(f"*{domain_name}") if _.is_dir()
        ]
        if not folders:
            if verbose:
                print(
                    f"[red]Cannot find n_outcomes for {domain_name}. Will ignore it[/red]"
                )
            return maxsize
        if len(folders) > 1:
            if verbose:
                print(
                    f"[red]Found multiple n_outcomes for {domain_name}.{folders}. Will allow it[/red]"
                )
            return 0
        return int(folders[0].name[:7])

    for i, record in enumerate(records):
        if outcomelimit <= 0 or n_outcomes(record["domain_name"]) <= outcomelimit:
            to_keep.append(i)
        record["year"] = year
        record.update(
            dict(
                mech=src.stem.split("_")[-1],
                src=src,
                is_tau=is_tau,
                is_aor=is_aor,
                is_aot=is_aot,
                output=output,
                ignore_path=ignore_path,
                ignore_at_output=ignore_at_output,
                ignore_at_source=ignore_at_source,
            )
        )
    if verbose and outcomelimit > 0:
        print(f"Found {len(records)} records from {src}")
    records = [records[i] for i in to_keep]
    print(f"Added {len(records)} records from {src}")
    if randomize:
        shuffle(records)
    return records


def process(
    record: dict[str, Any],
    dry: bool = False,
    timeout: int = 720 * 60,
    trials: int = 1,
    n_steps: int = 0,
    f_steps: float = 0,
    existing: list[Path] = [],
    script: str = "tryrun.sh",
    n_retries: int = 0,
) -> dict[str, Any]:
    src = record["src"]
    is_tau = record["is_tau"]
    is_aor = record["is_aor"]
    is_aot = record["is_aot"]
    output = record["output"]
    ignore_path = record["ignore_path"]
    src = src.absolute()
    s = record["strategy_name"].split("-")
    first, second = s[0], s[-1]
    year = record.get("year", 0)
    if record["f0cat"] < 0.0 and record["f1cat"] < 0:
        fpart = []
    else:
        fpart = ["-f", str(record["f0cat"]), "-F", str(record["f1cat"])]
    if is_tau:
        spart = ["-t", first, "-T", second] if first != second else ["-t", first]
    else:
        spart = ["-a", first, "-b", second] if first != second else ["-a", first]
    if is_aor:
        spart.append("-r")
    if is_aot:
        spart.append("-l")
    base_command = [
        script,
        "-R",
        "-s",
        "-o",
        output,
        "-d",
        record["domain_name"].split("@")[0],
        # "-z",
        # n_steps,
        # "-Z",
        # f_steps,
    ]
    if n_retries:
        base_command += ["-A", n_retries]
    if year > 0:
        base_command += ["-y", year]
    command = base_command + fpart + spart
    if output and not record.get("ignore_at_output", False):
        command += ["-I", Path(output).absolute()]
    if ignore_path is not None and not record.get("ignore_at_source", False):
        command += ["-i", ignore_path]
    if existing:
        for r, e in zip(["k", "K", "j", "J"], existing):
            command += [f"-{r}", Path(e).absolute()]

    if trials > 1:
        command += ["-n", str(trials)]

    command = [str(_) for _ in command]
    if dry:
        print(" ".join(command))
        return record

    try:
        subprocess.run(command, timeout=timeout)
    except TimeoutError:
        print(f"[red]{' '.join(command)} timed out[/red]")
    except Exception:
        print(f"[red]{' '.join(command)} FAILED[/red]")
    return record


def main(
    src: Path,
    ignore: str = None,  # type: ignore
    output: str = "",
    include: list[str] = [],
    exclude: list[str] = [],
    outcomelimit: int = 0,
    dry: bool = False,
    timeout: int = 720 * 60,
    random: bool = True,
    reverse: bool = False,
    max_cores: int = 0,
    trials: int = 1,
    missing_all: bool = True,
    missing_some: bool = True,
    n_steps: int = -1,
    f_steps: float = -1,
    tau_native: bool = True,
    randomize: bool = True,
    year: int = -1,
    existing: list[Path] = [],
    script: str = "tryrun.sh",
    aop: bool = True,
    tau: bool = True,
    adapters: bool = True,
    ignore_at_output: bool = True,
    ignore_at_source: bool = True,
    n_retries: int = 0,
):
    if not tau_native:
        exclude = list(set(list(exclude) + TAUNATIVE))
    records = []
    pattern = (
        "**/missing*.csv"
        if missing_all and missing_some
        else ("**/missingall*.csv" if missing_all else "**/missingsome*.csv")
    )
    params = dict(
        ignore=ignore,
        output=output,
        include=include,
        exclude=exclude,
        outcomelimit=outcomelimit,
        randomize=randomize,
        year=year,
        ignore_adapters=not adapters,
        ignore_at_output=ignore_at_output,
        ignore_at_source=ignore_at_source,
    )
    if src.is_dir():
        files = list(_ for _ in src.glob(pattern))
        if random:
            shuffle(files)
        for f in files:
            if not aop and "AO" in f.name:
                continue
            if not tau and "TAU" in f.name:
                continue
            records += collect(f, **params)
    else:
        if not (not aop and "AO" in src.name) and not (not tau and "TAU" in src.name):
            records += collect(src, **params)

    nrecords = len(records)
    if nrecords == 0:
        print("[blue]NOTHING to complete[/blue]")
    if random:
        shuffle(records)
    elif reverse:
        records.reverse()
    print(f"Will work on {len(records)} missing records")
    params2 = dict(
        dry=dry,
        timeout=timeout,
        trials=trials,
        n_steps=n_steps,
        f_steps=f_steps,
        existing=existing,
        script=script,
        n_retries=n_retries,
    )

    if max_cores < 0:
        for i, record in track(
            enumerate(records), total=len(records), description="Completing ..."
        ):
            print(
                f" {i} / {nrecords} [green]Completed[/green] ({i/nrecords:4.2%}). Starting "
                f"  {record['mech']}: {record['strategy_name']} on {record['domain_name']}"
            )
            process(record=record, **params2)
    else:
        futures = []
        cpus = min(cpu_count(), max_cores) if max_cores else cpu_count()
        with ProcessPoolExecutor(max_workers=cpus) as pool:
            for record in track(records, description="Submitting ..."):
                futures.append(pool.submit(process, record=record, **params2))
            print(f"[bold blue]Will work on {len(records)} domains[/bold blue]")
            for i, f in track(
                enumerate(as_completed(futures)),
                total=len(futures),
                description="Preparing ...",
            ):
                record = f.result()
                if record:
                    print(
                        f" {i+1} / {nrecords} [green]Completed[/green] ({(i+1)/nrecords:4.2%}). Completed "
                        f"  {record['mech']}: {record['strategy_name']} on {record['domain_name']}"
                    )
                else:
                    print(
                        f" {i+1} / {nrecords} [green]Completed[/green] ({(i+1)/nrecords:4.2%})."
                    )


if __name__ == "__main__":
    typer.run(main)
