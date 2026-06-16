from pathlib import Path

from helpers.utils import read_stats_of
from mechanisms import TAUMechanism
from negmas.gb.mechanisms.base import Mechanism
from negmas.gb.negotiators import GBNegotiator, WARNegotiator
from rich import print

from negmas import Scenario

trials = [
    dict(
        year=2013,
        d="DogChoosing",
        # f0=-1,
        # f1=-1,
        f0=1.0,
        f1=0.9,
        s1=WARNegotiator,
        s2=WARNegotiator,
        m=TAUMechanism,
    ),
    # dict(
    #     year=2015,
    #     d="BankRobbery",
    #     # f0=-1,
    #     # f1=-1,
    #     f0=1.0,
    #     f1=0.5,
    #     s1=CABNegotiator,
    #     s2=CABNegotiator,
    #     m=TAUMechanism,
    # ),
    # dict(
    #     year=2012,
    #     d="FiftyFifty",
    #     f0=1.0,
    #     f1=1.0,
    #     s1=CABNegotiator,
    #     s2=CABNegotiator,
    #     m=TAUMechanism,
    # ),
]


def find_dominant(u: tuple[float, ...], lst: list[tuple[float, ...]], o, olst) -> int:
    for i, (L, op) in enumerate(zip(lst, olst)):
        if tuple(o) == tuple(op):
            continue
        if all(a >= b for a, b in zip(L, u)) and any(a > b for a, b in zip(L, u)):
            return i
    return -1


def run_once(
    year: int,
    d: str,
    f0: float,
    f1: float,
    s1: type[GBNegotiator],
    s2: type[GBNegotiator],
    m: type[Mechanism],
):
    path = Path(__file__).parent.parent / "scenarios"
    if year:
        path /= f"y{year}"
    paths = [_ for _ in path.glob("**/*") if _.is_dir() and _.name.endswith(d)]
    path = paths[0]
    Path(str(path).replace("scenarios", "rank_scenarios"))

    scenario = Scenario.from_genius_folder(path)
    ordinal = Scenario.from_genius_folder(path)
    assert scenario is not None
    assert ordinal is not None
    ordinal_stats = ordinal.calc_stats()
    stats = read_stats_of(path, 0, f0, f1)
    # print(list(stats.keys()))
    # print(list(stats["cardinal"].keys()))
    # print(list(stats["ordinal"].keys()))
    if f0 > -0.5 and f1 > -0.5:
        for u, r in zip(
            scenario.ufuns[:2],
            stats.get("reserved_values", None),
        ):
            u.reserved_value = r
        for u in scenario.ufuns[2:]:
            u.reserved_value = 0
    neg = m(outcome_space=scenario.outcome_space)
    neg.add(s1(ufun=scenario.ufuns[0]))
    for u in scenario.ufuns[1:]:
        neg.add(s2(ufun=u))
    state = neg.run()
    agreement = state.agreement
    utils = tuple(_(agreement) for _ in scenario.ufuns)
    reserved = tuple(_.reserved_value for _ in scenario.ufuns)
    print(f"Will use reserved: {reserved}")
    assert agreement is not None
    for x in ("cardinal", "ordinal"):
        for k, v in stats[x].items():
            if (
                not k.endswith("_outcomes") and not k.endswith("_utils")
            ) or not isinstance(v, list):
                continue
            stats[x][k] = [tuple(_) for _ in v]
    # print(stats["cardinal"]["pareto_utils"])
    pareto = stats["cardinal"]["pareto_outcomes"]
    i = find_dominant(
        utils,
        stats["cardinal"]["pareto_utils"],
        agreement,
        pareto,
    )
    assert (
        i < 0
    ), f"{stats['cardinal']['pareto_outcomes'][i]} dominates {agreement=}\n{utils=}\n{stats['cardinal']['pareto_utils'][i]}\n{reserved=}"
    assert (
        agreement in stats["cardinal"]["pareto_outcomes"]
    ), f"{agreement=} not cardinal Pareto\n{utils=}\n{reserved=}"
    assert (
        agreement in stats["ordinal"]["pareto_outcomes"]
    ), f"{agreement=} not ordinal Pareto\n{utils=}\n{reserved=}"
    fair, fairutils = [], []
    s = scenario.calc_stats()
    fair1 = (
        s.nash_outcomes
        + s.modified_kalai_outcomes
        + s.kalai_outcomes
        + ordinal_stats.nash_outcomes
        + ordinal_stats.modified_kalai_outcomes
        + ordinal_stats.kalai_outcomes
    )
    fair1utils = (
        s.nash_utils
        + s.modified_kalai_utils
        + s.kalai_utils
        + ordinal_stats.nash_utils
        + ordinal_stats.modified_kalai_utils
        + ordinal_stats.kalai_utils
    )
    for x in ("cardinal", "ordinal"):
        for k in ("nash", "kalai", "modified_kalai"):
            fair += list(stats[x][f"{k}_outcomes"])
            fairutils += list(stats[x][f"{k}_utils"])
    assert (
        agreement in fair
    ), f"{agreement=} is not fair\n{utils=}\n{reserved=}\n{fair}\n{fairutils}"
    assert (
        agreement in fair1
    ), f"{agreement=} is not fair\n{utils=}\n{reserved=}\n{fair1}\n{fair1utils}"
    print(agreement)
    print(utils)
    # assert (
    #     fair == fair1
    # ), f"Saved Fair: {fair}\nCalculated Fair: {fair1}\n{fairutils=}\n{fair1utils=}\n{set(pareto)}\n{s}\n{ordinal_stats}"


def main():
    for d in trials:
        print(d)
        run_once(**d)


if __name__ == "__main__":
    main()
