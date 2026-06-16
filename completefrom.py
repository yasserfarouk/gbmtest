# #!/usr/bin/env python3
#
# import pandas as pd
# from pathlib import Path
# from typing import Any
#
# import typer
# from rich import print
# from rich.progress import track
#
#
# def process(
#     dst: Path,
#     src: Path,
#     mech: list[str] = [],
#     dry: bool = False,
# ) -> dict[str, Any]: ...
#
#
# def main(
#     stats: Path,
#     src: Path,
#     mech: list[str] = [],
#     dry: bool = False,
# ):
#     records = []
#     pattern = "**/stats*.csv"
#     if stats.is_dir():
#         files = list(_ for _ in stats.glob(pattern))
#         dsts = [f.parent.parent / f.name/  for f in files]
#     else:
#         files = [stats]
#     for f in files:
#         missing = pd.read_csv(f)
#
#     for i, record in track(
#         enumerate(records), total=len(records), description="Completing ..."
#     ):
#         print(
#             f" {i} / {nrecords} [green]Completed[/green] ({i/nrecords:4.2%}). Starting "
#             f"  {record['mech']}: {record['strategy_name']} on {record['domain_name']}"
#         )
#         process(record=record, **params2)
#
#
# if __name__ == "__main__":
#     typer.run(main)
