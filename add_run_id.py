#!/usr/bin/env python3

from pathlib import Path

import typer
from rich import print


def main(src: Path, verbose: bool = True):
    files = [_ for _ in src.absolute().glob("**/*.csv")]
    if verbose:
        print(f"[blue]Will work on {len(files)} files[/blue]")

    for fname in files:
        if fname.is_dir():
            continue
        with open(fname, "r") as f:
            lines = f.readlines()
            if verbose:
                print(f"Working on {fname} ({len(lines)} lines)")
            if len(lines) < 1:
                print(f"\t[red]{fname} has no records[/red]")
            if "run_id" in lines[0]:
                if verbose:
                    print("\t[green]Already has run_id in its first line[/green]")
            else:
                hashes = [hash(_) for _ in lines[1:]]
                for i, (LL, h) in enumerate(zip(lines, ["run_id"] + hashes)):
                    has_end = LL[-1] == "\n"
                    if has_end:
                        lines[i] = LL[:-1] + f',"{h}"\n'
                    else:
                        lines[i] = LL[:-1] + f',"{h}"'
            if "failed_after_init" in lines[0]:
                if verbose:
                    print(
                        "\t[green]Already has failed_after_init in its first line[/green]"
                    )
            else:
                failures = [False for _ in lines[1:]]
                for i, (LL, h) in enumerate(
                    zip(lines, ["failed_after_init"] + failures)
                ):
                    has_end = LL[-1] == "\n"
                    if has_end:
                        lines[i] = LL[:-1] + f",{h}\n"
                    else:
                        lines[i] = LL[:-1] + f",{h}"
            if "trial" in lines[0]:
                if verbose:
                    print("\t[green]Already has trial in its first line[/green]")
            else:
                trials = [0 for _ in lines[1:]]
                for i, (LL, h) in enumerate(zip(lines, ["trial"] + trials)):
                    has_end = LL[-1] == "\n"
                    if has_end:
                        lines[i] = LL[:-1] + f",{h}\n"
                    else:
                        lines[i] = LL[:-1] + f",{h}"

            found_at_year = False
            for i, LL in enumerate(lines):
                if ",domain" in LL:
                    for year in (2021, 2022):
                        x = f"@{year}"
                        if x in LL:
                            found_at_year = True
                            lines[i] = LL.replace(x, "")
            if not found_at_year:
                if verbose:
                    print(
                        "\t[green]Found no cases with @year in the domain name[/green]"
                    )

            found_at_year = False
            dstr = ",domain"
            for i, LL in enumerate(lines):
                if i == 0:
                    continue
                if dstr in LL:
                    indx = LL.index(dstr)
                    if indx < 0:
                        print("[red]Cannot find domain in a file containing it[/red]")
                    indx += len(dstr) + 3
                    year = LL[indx : indx + 4]
                    lines[i] = LL.replace(dstr, f"{dstr}{year}")
                    found_at_year = True
            if not found_at_year:
                if verbose:
                    print(
                        "\t[green]Found no cases that needed to add the year to domain name in the domain name[/green]"
                    )
        with open(fname, "w") as f:
            f.writelines(lines)


if __name__ == "__main__":
    typer.run(main)
