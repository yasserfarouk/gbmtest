from pathlib import Path
from re import match

import typer
from rich import print

GROUPS = [
    "domain_name",
    "f0",
    "f1",
    "perm_indx",
    "time_limit",
    "n_rounds",
    "mechanism_name",
    "strategy_name",
]


def main(
    files: list[Path],
    pattern: str,
    output: Path = Path.cwd() / "excluded.csv",
    regex: bool = False,
    exclude: bool = True,
    verbose: bool = False,
    dry: bool = False,
) -> None:
    extra = []
    for file_path in files:
        if file_path.is_dir():
            extra += list(_ for _ in file_path.glob("**/*.csv"))
    files += extra

    def filter(x: str, pattern: str) -> bool:
        if regex:
            return match(pattern, x) if not exclude else not match(pattern, x)
        return pattern in x if not exclude else pattern not in x

    total_found, total_kept = 0, 0
    for file_path in files:
        if verbose:
            print(f"Reading from {file_path}", end="", flush=True)
        if file_path.is_dir():
            continue
        try:
            with open(file_path, "r") as f:
                lines = f.readlines()
            n = len(lines) - 1
            if n < 1:
                if verbose:
                    print("[yellow] No records [/yellow]")
                continue
            total_found += n
            lines = [lines[0]] + [_ for _ in lines[1:] if filter(_, pattern)]
            m = len(lines) - 1
            total_kept += m
            if verbose:
                if n == m:
                    print(" [green]OK[/green]")
                else:
                    print(
                        f" [yellow]{'removed' if not dry else 'will remove'} [/yellow] {n-m} lines"
                    )
            if dry or n == m:
                continue
            with open(file_path, "w") as f:
                f.writelines(lines)

        except Exception as e:
            print(f"[red]ERROR[/red] in {file_path}: {e}")

    if total_kept != total_found or verbose:
        if verbose:
            print("\n\n")
        print(
            f"Found {total_found} records in {len(files)} files, kept {total_kept} of them ({(total_kept+1)/(total_found +1):4.2%} approx.)"
        )


if __name__ == "__main__":
    typer.run(main)
