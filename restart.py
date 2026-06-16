#!/usr/bin/env python3

import subprocess
from datetime import datetime
from pathlib import Path
from time import perf_counter, sleep

import typer
from negmas.helpers import humanize_time
from rich import print


def main(
    seconds: int,
    trials: int,
    command: str,
    delay: int = 10,
    final_no_limit_trial: bool = True,
    restart_bridge: bool = True,
    pass_trial_number: bool = False,
):
    all_start = perf_counter()
    for i in range(trials):
        strt = perf_counter()
        rc = 0
        try:
            # rc = TimeoutCaller.run(
            #     lambda: subprocess.run(command.split(" ")), seconds
            # ).returncode
            rc = subprocess.run(
                command.split(" ") + ([str(i)] if pass_trial_number else []),
                timeout=seconds,
            )
            if rc == 0:
                print(
                    f"---- Completed without error on {datetime.now()} in {humanize_time(perf_counter() - strt, show_ms=True)}"
                )
                break
            print(
                f"--- trial {i} of {trials} COMPLETED with error {rc} on {datetime.now()} in {humanize_time(perf_counter() - strt, show_ms=True)}.\n",
                flush=True,
            )
        except (TimeoutError, subprocess.TimeoutExpired):
            print(
                f"--- trial {i} of {trials} TIMEDOUT on {datetime.now()} in {humanize_time(perf_counter() - strt, show_ms=True)}\n",
                flush=True,
            )
            if restart_bridge:
                sleep(delay)
                subprocess.run(["killall", "java"])
                sleep(delay)
                subprocess.Popen(
                    [
                        "java",
                        "-jar",
                        str(Path.home() / "negmas" / "files" / "geniusbridge.jar"),
                    ]
                )
                sleep(delay)
        except Exception as e:
            print(
                f"--- trial {i} of {trials} Raised Exception with error {rc} on {datetime.now()} in {humanize_time(perf_counter() - strt, show_ms=True)}\n{e}.\n",
                flush=True,
            )
    else:
        if final_no_limit_trial:
            print(
                f"--- Final trial after {trials} Started after {humanize_time(perf_counter() - all_start, show_ms=False)}\n",
                flush=True,
            )
            subprocess.run(command.split(" "))

    print(
        f"--- DONE after {humanize_time(perf_counter() - all_start, show_ms=False)}\n",
        flush=True,
    )


if __name__ == "__main__":
    typer.run(main)
