import sys
from enum import Enum
from functools import partial
from pathlib import Path
from time import perf_counter

import matplotlib
import matplotlib.pyplot as plt
import typer
from negmas.gb.adapters.tau import TAUNegotiatorAdapter
from negmas.gb.evaluators.tau import INFINITE
from negmas.gb.mechanisms.mechanisms import TAUMechanism
from negmas.gb.negotiators.cab import CABNegotiator, CARNegotiator
from negmas.gb.negotiators.war import WABNegotiator, WARNegotiator
from negmas.genius.gnegotiators import Atlas3, NiceTitForTat
from negmas.helpers import unique_name
from negmas.inout import Scenario
from negmas.preferences.ops import distance_between as distance_to
from negmas.preferences.ops import distance_to as pareto_dist
from negmas.sao.negotiators import AspirationNegotiator, MiCRONegotiator
from rich import print

from negmas import nash_points, pareto_frontier

BASE_FOLDER = Path(__file__).parent.parent.parent
SCENARIOS_FOLDER = BASE_FOLDER / "scenarios"
FIGS_FOLDER = BASE_FOLDER / "figs"
FIGS_PATH = FIGS_FOLDER / "examples"
matplotlib.use("TkAgg")
# plt.rcParams["figure.figsize"] = (20, 20)
# plt.rcParams.update({"text.usetex": True, "font.family": "Helvetica"})
# plt.rcParams.update({"font.size": 30})
# # plt.rcParams.update({"font.labelsize": 30})
# matplotlib.rcParams["legend.fontsize"] = 30


class TauAspiration(TAUNegotiatorAdapter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, base=AspirationNegotiator())  # type: ignore


class TauNiceTitForTat(TAUNegotiatorAdapter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, base=NiceTitForTat())


class TauMiCRO(TAUNegotiatorAdapter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, base=MiCRONegotiator())


class TauAtlas3(TAUNegotiatorAdapter):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, base=Atlas3())


class Strategies(Enum):
    CAB = "cab"
    WAB = "wab"
    WAR = "war"
    CAR = "car"
    WAN = "wan"
    CAN = "can"
    ASP = "asp"
    NTFT = "ntft"
    ATLAS3 = "atlas3"
    MiCRO = "micro"


STRATEGY = {
    Strategies.CAB: CABNegotiator,
    Strategies.WAB: WABNegotiator,
    Strategies.CAR: CARNegotiator,
    Strategies.WAR: WARNegotiator,
    Strategies.CAN: CARNegotiator,
    Strategies.WAN: WARNegotiator,
    Strategies.ASP: TauAspiration,
    Strategies.NTFT: TauNiceTitForTat,
    Strategies.ATLAS3: TauAtlas3,
    Strategies.MiCRO: TauMiCRO,
}


class Experiments(Enum):
    E1 = "e1"
    E2 = "e2"
    E3 = "e3"
    E4 = "e4"
    E5 = "e5"
    E6 = "e6"
    Complete = "complete"
    AllRational = "all-rational"
    NoneRational = "none-rational"
    Large = "large"
    Small = "small"
    Difficult = "difficult"
    Free = "free"


def report_results(
    m: TAUMechanism,
    outcome_space,
    ufuns,
    title=None,
    show=True,
    save=True,
    verbose=True,
    path=FIGS_PATH,
):
    print(f"[cyan][bold]{title}[/bold][/cyan]")
    outcomes = list(outcome_space.enumerate_or_sample())
    pareto, _ = pareto_frontier(ufuns, outcomes=outcomes)
    nash, _ = nash_points(ufuns, pareto)[0]
    valid_outcomes = [
        set(_ for _ in outcomes if u(_) > u.reserved_value) for u in ufuns
    ]
    if verbose:
        print(valid_outcomes)
    rational_outcomes = list(valid_outcomes[0].intersection(valid_outcomes[1]))
    if not rational_outcomes:
        print("No rational outcomes are found. will not converge to an agreement")
    elif verbose:
        print(f"The set of rational outcome is: {rational_outcomes}")
    # print("Negotiation Trace:\n", m.full_trace)
    print("Agreement: ", m.agreement)
    agreement_utils = tuple(u(m.agreement) for u in ufuns)
    print("Pareto Distance: ", pareto_dist(agreement_utils, pareto))
    print("Nash Distance: ", distance_to(agreement_utils, nash))  # type: ignore
    for item in m.full_trace:
        indx = int(item.negotiator[-1])
        valid = valid_outcomes[indx]
        if item.offer is not None and item.offer not in valid:
            print(f"[red]{item.offer} not in {indx}'s valid outcomes: {valid}[/red]")
    assert (
        m.agreement is None or m.agreement in rational_outcomes
    ), f"Agreement {agreement_utils} is [red]IRRATIONAL[/red]"
    if save or show:
        m.plot(only2d=True)
        figM = plt.get_current_fig_manager()
        figM.resize(*figM.window.maxsize())
        # if title:
        #     plt.suptitle(title, y=1.05)
    if save:
        if not title:
            title = unique_name(base="example", sep="")
        for a, b in (
            (" ", ""),
            ("+", "-"),
            ("/", "_"),
            (":", "-"),
            ("(", "-"),
            (")", ""),
        ):
            title = title.replace(a, b)
        title = title.lower() + ".pdf"
        path.mkdir(parents=True, exist_ok=True)
        plt.savefig(path / title, bbox_inches="tight")
    if show:
        plt.show()


def run_negotiation(
    outcome_space,
    ufuns,
    strategy_name: Strategies,
    min_unique=0,
    verbose=False,
    title="TAU+CAB",
    show=True,
    save=True,
):
    strategy = STRATEGY[strategy_name]
    title = title.replace("CAB", str(strategy_name).split(".")[-1].upper())
    if min_unique < 0:
        min_unique = INFINITE
    _start = perf_counter()
    m = TAUMechanism(
        outcome_space=outcome_space,
        min_unique=min_unique,
        n_steps=outcome_space.cardinality + 3,
    )
    for i, u in enumerate(ufuns):
        if u is None:
            sys.exit(1)
        neg = strategy(name=f"n{i}", id=f"n{i}")
        neg.id = f"n{i}"
        m.add(neg, ufun=u)  # type: ignore
    m.run()
    t = perf_counter() - _start
    report_results(m, outcome_space, ufuns, title, show, save, verbose)
    return t


def example_1_completeness(show, save, verbose, strategy_name, beta: int = 0):
    domain = Scenario.from_genius_folder(
        f"{SCENARIOS_FOLDER}/y2011/0000003NiceOrDie/",
        ignore_discount=True,
        ignore_reserved=False,
    )  # type: ignore
    domain: Scenario
    domain.ufuns[0].reserved_value = 0
    domain.ufuns[1].reserved_value = 0.9
    return run_negotiation(
        domain.outcome_space,
        domain.ufuns,
        strategy_name,
        title=f"TAU+CAB: {'Complete' if 0 <= beta<2 else 'Incomplete'}",
        show=show,
        verbose=verbose,
        save=save,
        min_unique=beta,
    )


def free_run(show, save, verbose, strategy_name, folder: Path | None, beta: int = 0):
    if folder is None:
        print("[red]Error: Must pass folder for free runs[/red]")
        sys.exit(1)
    domain: Scenario = Scenario.from_genius_folder(
        folder, ignore_discount=True, ignore_reserved=False
    )  # type: ignore
    domain.ufuns[0].reserved_value = 0.3
    domain.ufuns[1].reserved_value = 0.4
    ufuns, outcome_space = domain.ufuns, domain.outcome_space
    return run_negotiation(
        outcome_space,
        ufuns,
        strategy_name,
        show=show,
        save=save,
        verbose=verbose,
        title=f"TAU+CAB: {str(folder.name)}",
        min_unique=beta,
    )


def example_5_large(show, save, verbose, strategy_name, beta: int = 0):
    folder = f"{SCENARIOS_FOLDER}/y2013/0015625Kitchen/"
    domain: Scenario = Scenario.from_genius_folder(
        folder, ignore_discount=True, ignore_reserved=False
    )  # type: ignore
    domain.ufuns[0].reserved_value = 0.95
    domain.ufuns[1].reserved_value = 0.95
    ufuns, outcome_space = domain.ufuns, domain.outcome_space
    return run_negotiation(
        outcome_space,
        ufuns,
        strategy_name,
        show=show,
        save=save,
        verbose=verbose,
        title="TAU+CAB: Example (Kitchen)",
        min_unique=beta,
    )


def example_6_difficult(show, save, verbose, strategy_name, beta: int = 0):
    folder = f"{SCENARIOS_FOLDER}/y2012/0000128Outfit/"
    domain: Scenario = Scenario.from_genius_folder(
        folder, ignore_discount=True, ignore_reserved=False
    )  # type: ignore
    domain.ufuns[0].reserved_value = 0.8
    domain.ufuns[1].reserved_value = 0.9
    ufuns, outcome_space = domain.ufuns, domain.outcome_space
    return run_negotiation(
        outcome_space,
        ufuns,
        strategy_name,
        show=show,
        save=save,
        verbose=verbose,
        title="TAU+CAB: Example (Outfit)",
        min_unique=beta,
    )


def example_4_small(show, save, verbose, strategy_name, beta: int = 0):
    folder = f"{SCENARIOS_FOLDER}/y2012/0000128Outfit/"
    domain: Scenario = Scenario.from_genius_folder(
        folder, ignore_discount=True, ignore_reserved=False
    )  # type: ignore
    domain.ufuns[0].reserved_value = 0.5
    domain.ufuns[1].reserved_value = 0.6
    ufuns, outcome_space = domain.ufuns, domain.outcome_space
    return run_negotiation(
        outcome_space,
        ufuns,
        strategy_name,
        show=show,
        save=save,
        verbose=verbose,
        title="TAU+CAB: Example (Outfit)",
        min_unique=beta,
    )


def example_2_all_rational(show, save, verbose, strategy_name, beta: int = 0):
    domain = Scenario.from_genius_folder(
        f"{SCENARIOS_FOLDER}/y2011/0000003NiceOrDie/",
        ignore_discount=True,
        ignore_reserved=False,
    )  # type: ignore
    domain: Scenario
    domain.ufuns[0].reserved_value = 0
    domain.ufuns[1].reserved_value = 0
    return run_negotiation(
        domain.outcome_space,
        domain.ufuns,
        strategy_name,
        title="TAU+CAB: All Rational (Success)",
        show=show,
        verbose=verbose,
        save=save,
        min_unique=beta,
    )


def example_3_none_rational(show, save, verbose, strategy_name, beta: int = 0):
    domain = Scenario.from_genius_folder(
        f"{SCENARIOS_FOLDER}/y2011/0000003NiceOrDie/",
        ignore_discount=True,
        ignore_reserved=False,
    )  # type: ignore
    domain: Scenario
    domain.ufuns[0].reserved_value = 0.9
    domain.ufuns[1].reserved_value = 0.9
    return run_negotiation(
        domain.outcome_space,
        domain.ufuns,
        strategy_name,
        title="TAU+CAB: No Rational (Expected Failure)",
        show=show,
        verbose=verbose,
        save=save,
        min_unique=beta,
    )


def main(
    experiment: Experiments,
    strategy: Strategies,
    show: bool = True,
    save: bool = True,
    verbose: bool = True,
    beta: int = 0,
    domain: Path = None,  # type: ignore
    path: Path = FIGS_PATH,
):
    global FIGS_PATH
    FIGS_PATH = path
    {
        Experiments.E1: example_1_completeness,
        Experiments.E2: example_2_all_rational,
        Experiments.E3: example_3_none_rational,
        Experiments.E4: example_4_small,
        Experiments.E5: example_5_large,
        Experiments.E6: example_6_difficult,
        Experiments.Complete: example_1_completeness,
        Experiments.AllRational: example_2_all_rational,
        Experiments.NoneRational: example_3_none_rational,
        Experiments.Small: example_4_small,
        Experiments.Large: example_5_large,
        Experiments.Difficult: example_6_difficult,
        Experiments.Free: partial(free_run, folder=domain),
    }[experiment](show, save, verbose, strategy, beta=beta)


if __name__ == "__main__":
    typer.run(main)
