from pathlib import Path

import pandas as pd
import typer
from rich import print


def main(
    files: list[Path],
    output: Path,
    col: list[str] = ["run_id", "strategy_name", "trial", "agreement"],
    verbose: bool = False,
) -> None:
    x = []
    extra = []
    for file_path in files:
        if file_path.is_dir():
            extra += list(_ for _ in file_path.glob("**/*.csv"))
    files += extra
    for file_path in files:
        if verbose:
            print(f"Reading from {file_path}")
        if file_path.is_dir():
            continue
        try:
            data = pd.read_csv(file_path)  # type: ignore
            print(f"  Found {len(data)} records")
        except Exception as e:
            print(f"[red] FAILED to read {file_path}[/red]: {e}")
            continue
        x.append(data)  # type: ignore
    data = pd.concat(x, ignore_index=True)
    print(f"Read {len(data)} records")
    nbefore = len(data)
    if len(data) < 1:
        print("Nothing to do")
        return
    data = data.groupby(col).tail(1)
    nafter = len(data)
    if nafter == nbefore:
        print(
            "[green]OK[/green] No repetitions found. Will still save the combined data at {output}"
        )
    else:
        print(
            f"[magenta]  Removed {nbefore - nafter} [{(nbefore - nafter)/nbefore:4.2%}] keeping {nafter} records (results are in {output})[/magenta]"
        )
    data.to_csv(output, index=False)


if __name__ == "__main__":
    typer.run(main)
