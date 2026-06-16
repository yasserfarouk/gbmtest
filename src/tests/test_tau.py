from pathlib import Path
from random import randint, random

import hypothesis.strategies as st
import pytest
from hypothesis import given, settings
from negmas.gb.negotiators import (
    CABNegotiator,
    CANNegotiator,
    CARNegotiator,
    WABNegotiator,
    WANNegotiator,
    WARNegotiator,
)
from negmas.helpers import unique_name
from negmas.helpers.inout import load
from negmas.inout import Scenario, UtilityFunction, make_os
from negmas.outcomes import make_issue
from negmas.preferences.ops import get_ranks
from negmas.situated.world import Negotiator

from ..mechanisms import TAUMechanism

ALL = [
    WARNegotiator,
    CARNegotiator,
    WANNegotiator,
    CANNegotiator,
    WABNegotiator,
    CABNegotiator,
]
COMPLETE = [
    CABNegotiator,
    CARNegotiator,
    WANNegotiator,
    WABNegotiator,
    WARNegotiator,
    CANNegotiator,
]
INCOMPLETE = list(set(ALL).difference(set(COMPLETE)))
OPTIMAL = [
    CABNegotiator,
    WARNegotiator,
    WABNegotiator,
    WANNegotiator,
    CANNegotiator,
    CARNegotiator,
]
UNOPTIMAL = list(set(ALL).difference(set(OPTIMAL)))
FAIR = [CABNegotiator]
UNFAIR = list(set(ALL).difference(set(FAIR)))
NFAIR = []
KFAIR = []

DOMAINS = [
    Scenario.from_genius_folder(_)
    for _ in (Path(__file__).parent.parent / "scenarios" / "domains2022").glob("**/*")
    if _.is_dir()
]

NTRIALS = 100


def _make_random(conflict: float) -> Scenario:
    os = make_os([make_issue(randint(2, 6)) for _ in range(4)])
    ufuns = UtilityFunction.generate_bilateral(
        list(os.enumerate_or_sample()), conflict_level=conflict
    )
    for u in ufuns:
        u.reserved_value = random() * 0.95
    for u in ufuns:
        u.outcome_space = os
    scenario = Scenario(
        outcome_space=os,
        ufuns=ufuns,
        mechanism_type=TAUMechanism,
        mechanism_params=dict(),
    )
    scenario.mechanism_type = TAUMechanism
    return scenario


@given(scenario=st.sampled_from(DOMAINS), strategy=st.sampled_from(COMPLETE))
@settings(deadline=None)
def test_complete(scenario, strategy):
    scenario.mechanism_type = TAUMechanism
    session = scenario.make_session([strategy() for _ in scenario.ufuns])
    agreement = session.run().agreement
    assert agreement is not None


@given(strategy=st.sampled_from(COMPLETE), conflict=st.floats(0.2, 0.8))
@settings(deadline=None)
def test_complete_random(strategy, conflict):
    scenario = _make_random(conflict)
    session = scenario.make_session([strategy() for _ in scenario.ufuns])
    agreement = session.run().agreement
    assert agreement is not None


@given(strategy=st.sampled_from(INCOMPLETE), conflict=st.floats(0.2, 0.8))
@settings(deadline=None)
def test_incomplete(strategy: type[Negotiator], conflict):
    with pytest.raises(AssertionError):
        for _ in range(NTRIALS):
            scenario = _make_random(conflict)
            session = scenario.make_session([strategy() for _ in scenario.ufuns])
            agreement = session.run().agreement
            if agreement is None:
                path = Path(__file__).parent / "incomplete" / strategy.__name__
                path.mkdir(exist_ok=True, parents=True)
                scenario.to_genius_folder(path / unique_name(f"conflict{conflict}_"))
            assert agreement is not None


@given(scenario=st.sampled_from(DOMAINS), strategy=st.sampled_from(OPTIMAL))
@settings(deadline=None)
def test_optimal(scenario, strategy):
    scenario.mechanism_type = TAUMechanism
    session = scenario.make_session([strategy() for _ in scenario.ufuns])
    agreement = session.run().agreement
    utils = tuple(u(agreement) for u in scenario.ufuns)
    path = Path(scenario.outcome_space.name).parent
    stats = load(path / "stats.json")
    stats["pareto_outcomes"] = [tuple(_) for _ in stats["pareto_outcomes"]]
    assert agreement in stats["pareto_outcomes"], f"{agreement} not in pareto outcomes"
    assert not any(
        [utils[0] < _[0] and utils[1] < _[1] for _ in stats["pareto_utils"]]
    ), f"agreement utiltiies ({utils}) are dominated by some outcome in the Pareto front"


@given(strategy=st.sampled_from(OPTIMAL), conflict=st.floats(0.0, 1.0))
@settings(deadline=None)
def test_optimal_random(strategy, conflict):
    scenario = _make_random(conflict)
    session = scenario.make_session([strategy() for _ in scenario.ufuns])
    agreement = session.run().agreement
    utils = tuple(u(agreement) for u in scenario.ufuns)
    putils, poutcomes = session.pareto_frontier()
    assert agreement in poutcomes, f"{agreement} not in pareto outcomes"
    assert not any(
        [utils[0] < _[0] and utils[1] < _[1] for _ in putils]
    ), f"agreement utiltiies ({utils}) are dominated by some outcome in the Pareto front"


@given(strategy=st.sampled_from(UNOPTIMAL), conflict=st.floats(0.2, 0.8))
@settings(deadline=None)
def test_unoptimal_random(strategy: type[Negotiator], conflict):
    with pytest.raises(AssertionError):
        for _ in range(NTRIALS):
            scenario = _make_random(conflict)
            session = scenario.make_session([strategy() for _ in scenario.ufuns])
            agreement = session.run().agreement
            utils = tuple(u(agreement) for u in scenario.ufuns)
            putils, poutcomes = session.pareto_frontier()
            assert agreement in poutcomes, f"{agreement} not in pareto outcomes"
            assert not any(
                [utils[0] < _[0] and utils[1] < _[1] for _ in putils]
            ), f"agreement utiltiies ({utils}) are dominated by some outcome in the Pareto front"
            assert agreement is not None


@given(scenario=st.sampled_from(DOMAINS), strategy=st.sampled_from(FAIR))
@settings(deadline=None)
def test_fair(scenario, strategy):
    scenario.mechanism_type = TAUMechanism
    session = scenario.make_session([strategy() for _ in scenario.ufuns])
    agreement = session.run().agreement
    # agreement = scenario.outcome_space.sample(1)[0]
    # utils = tuple(u(agreement) for u in scenario.ufuns)
    ranks = tuple(get_ranks(u, [agreement])[0] for u in scenario.ufuns)
    path = Path(scenario.outcome_space.name).parent
    stats = load(path / "stats.json")
    stats["kalai_ordinal_outcomes"] = [
        tuple(_) for _ in stats["kalai_ordinal_outcomes"]
    ]
    assert (
        agreement in stats["kalai_ordinal_outcomes"]
    ), f"{agreement} not in the set of kalai ordinal outcomes"
    assert not any(
        [ranks[0] < _[0] and ranks[1] < _[1] for _ in stats["kalai_ranks"]]
    ), f"agreement ranks ({ranks}) are dominated by some outcome in the Kalai set of outcomes"


if KFAIR:

    @given(scenario=st.sampled_from(DOMAINS), strategy=st.sampled_from(KFAIR))
    @settings(deadline=None)
    def test_fair_kalai(scenario, strategy):
        scenario.mechanism_type = TAUMechanism
        session = scenario.make_session([strategy() for _ in scenario.ufuns])
        agreement = session.run().agreement
        # agreement = scenario.outcome_space.sample(1)[0]
        utils = tuple(u(agreement) for u in scenario.ufuns)
        # ranks = tuple(get_ranks(u, [agreement])[0] for u in scenario.ufuns)
        path = Path(scenario.outcome_space.name).parent
        stats = load(path / "stats.json")
        key, ukey = "kalai_outcomes", "kalai_utils"
        stats[key] = [tuple(_) for _ in stats[key]]
        assert (
            agreement in stats[key]
        ), f"{agreement} not in the set of {key.replace('_', ' ')}"
        assert not any(
            [utils[0] < _[0] and utils[1] < _[1] for _ in stats[ukey]]
        ), f"agreement utils ({utils}) are dominated by some outcome in the {key.replace('_', ' ')}"


if NFAIR:

    @given(scenario=st.sampled_from(DOMAINS), strategy=st.sampled_from(NFAIR))
    @settings(deadline=None)
    def test_fair_nash(scenario, strategy):
        scenario.mechanism_type = TAUMechanism
        session = scenario.make_session([strategy() for _ in scenario.ufuns])
        agreement = session.run().agreement
        # agreement = scenario.outcome_space.sample(1)[0]
        utils = tuple(u(agreement) for u in scenario.ufuns)
        # ranks = tuple(get_ranks(u, [agreement])[0] for u in scenario.ufuns)
        path = Path(scenario.outcome_space.name).parent
        stats = load(path / "stats.json")
        key, ukey = "nash_outcomes", "nash_utils"
        stats[key] = [tuple(_) for _ in stats[key]]
        assert (
            agreement in stats[key]
        ), f"{agreement} not in the set of {key.replace('_', ' ')}"
        assert not any(
            [utils[0] < _[0] and utils[1] < _[1] for _ in stats[ukey]]
        ), f"agreement utils ({utils}) are dominated by some outcome in the {key.replace('_', ' ')}"
