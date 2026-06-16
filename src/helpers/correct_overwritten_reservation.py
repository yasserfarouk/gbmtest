from pathlib import Path
from rich import print
import pandas as pd
import typer


def main(drop: bool = False, correct: bool = False, eps: float = 0.00001):
    dry = not drop and not correct
    dangerous = [
        "Shochan",
        "Ilan",
        "Goldie",
        "HardChaosNegotiator",
        "CARCAgent",
        "INegotiator",
        "TAKAgent",
        "KatlaNirAgent",
        "INegotiator",
    ]
    base = Path(__file__).parent.parent.parent / "server" / "y2024"
    for f in base.glob("*.csv"):
        df = pd.read_csv(f, index_col=None)
        ncols = len(df.columns)
        print(f"{f}: Found {len(df)} records ({ncols} columns)")
        # separate utils
        df[["u0", "u1"]] = df["agreement_utils"].str.extract(
            r"\((.*),(.*)\)", expand=True
        )
        df["u0"] = df["u0"].astype(float)
        df["u1"] = df["u1"].astype(float)
        total_changed = 0
        allconds = df["strategy_name"] == "__NONESENSE"
        for i, me in ((1, "first_"), (0, "second_")):
            for negotiator in dangerous:
                cond = (df[f"u{i}"] < df[f"reserved{i}"] - eps) & (
                    df[f"{me}strategy_name"] == negotiator
                )
                n = len(df[cond])
                if n < 1:
                    continue
                xx = df[cond][f"reserved{i}"] - df[cond][f"u{i}"]
                print(
                    f"Found {n} records for which {me}strategy_name is "
                    f"{negotiator} and opponent is irrational (u{i} < reserved{i})"
                    f" with min, avg, max irrationality of ({xx.min():4.2}, {xx.mean():4.2}, {xx.max():4.2})"
                )
                total_changed += n
                if correct:
                    df.loc[cond, f"u{i}"] = df.loc[cond, f"reserved{i}"]
                if drop:
                    allconds = (cond) | (allconds)
        df = df.drop(columns=["u0", "u1"])
        nbefore = nafter = len(df)
        assert len(df.columns) == ncols
        if dry:
            print(f"Will correct {total_changed} records")
            return
        if correct:
            print(f"Corrected {total_changed} records")
        if drop:
            print(f"Should drop {total_changed} records")
            df = df.loc[~(allconds), :]
            nafter = len(df)
            print(f"Actually dropped {nbefore-nafter} records")
        if (correct and total_changed) or (drop and nbefore != nafter):
            df.to_csv(f, index=False)
        print(f"Kept {len(df)} records {len(df)/nbefore:4.2%}")


if __name__ == "__main__":
    typer.run(main)
