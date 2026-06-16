# removes all runs that were registered as failures just because they did not complete in all attempts
from pathlib import Path

import pandas as pd
import typer
from rich import print


def correct_file(fname: Path, delete=False, verbose=False):
    fname = fname.absolute()
    data = pd.read_csv(fname)
    n = len(data)
    if "noffers" not in data.columns or "failed" not in data.columns:
        if verbose:
            print(f"Ignoring {fname} because it has no noffers or no failure column")
        return 0, 0
    if delete:
        data = data.loc[(~data.noffers.isna()) & (~data.failed), :]
        data = data.loc[(data.noffers.str.strip().str.len() > 0) & (~data.failed), :]
    else:
        data.loc[data.noffers.isna(), "failed"] = True
        data.loc[(data.noffers.str.strip().str.len() == 0), "failed"] = True
    m = len(data)
    if m != n or verbose:
        print(
            f"{'removed' if delete else 'marked as failed'} {n - m} of {n} records in {fname.parent.name}/{fname.name} keeping {m}"
        )
    data.to_csv(fname, index=False)
    return n, m


def main(
    dirs: list[Path] = [Path() / "results"], delete: bool = False, verbose: bool = False
):
    # dirs = []
    # if len(sys.argv) > 1:
    #     for a in sys.argv:
    #         a = Path(a).absolute()
    #         if a.exists():
    #             dirs.append(a)
    # else:
    #     dirs.append(Path() / "results")
    nfound, nfinal, k = 0, 0, 0
    for cwd in dirs:
        cwd = cwd.absolute()
        if not cwd.exists():
            continue
        if cwd.is_file() and cwd.suffix.endswith("csv"):
            correct_file(cwd, delete)
            continue
        if cwd.is_dir():
            for fname in cwd.glob("**/*.csv"):
                if fname.is_dir():
                    continue
                n, m = correct_file(fname, delete, verbose)
                if n > 0:
                    k += 1
                nfound += n
                nfinal += m

    m, n = nfinal, nfound
    print(
        f"{'removed' if delete else 'marked as failed'} {n - m} of {n} records in {k} files keeping {m}"
    )


if __name__ == "__main__":
    typer.run(main)
