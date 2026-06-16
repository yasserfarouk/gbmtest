import warnings
from collections import defaultdict
from pathlib import Path

import pandas as pd
import seaborn as sns
import typer
from helpers.utils import TAUNATIVE, read_data, refresh_values
from matplotlib import pyplot as plt
from pandas.errors import DtypeWarning, SettingWithCopyWarning
from rich import print

pd.set_option("display.max_columns", None)
pd.set_option("display.precision", 3)

warnings.filterwarnings("ignore", category=DtypeWarning)
warnings.filterwarnings("ignore", category=SettingWithCopyWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning)
sns.set_style("darkgrid")

MOVE_LEGEND_UP = True
DATA_LOC = Path(__file__).absolute().parent.parent / "servercleanaot"
SCENARIOS_LOC = Path(__file__).absolute().parent.parent / "scenarios"
BASE = Path(__file__).absolute().parent.parent / "figs" / "ica"
VALID_DATASETS_ORDERED = [
    "2010",
    "2011",
    "2012",
    "2013",
    "2015",
    "2016",
    "2017",
    "2018",
    "2024",
    # "final",
]
BILATERAL_YEARS = [2010, 2011, 2012, 2013, 2014, 2019, 2020, 20021, 2022, 2024]
MULTILATERAL_YEARS = [2015, 2016, 2017, 2018]
VALID_DATASETS = set(VALID_DATASETS_ORDERED)
DIFFICULTY = "Rational Fraction"
OPPOSITION = "Opposition Level"
XCOND = ("Size", DIFFICULTY, "Year")
STRATEGY_TYPE = "Strategy Type"
# QUALITY_PRIVACY = "Quality/Privacy Balance"
OPP, RES = "opposition", "reserved_values"
IRRATIONAL_SECOND = ("AgentK", "NiceTfT", "AgentGG", "Caduceus")
PIVOT_AGENT = [
    # ["Domain"],
    # ["Strategy"],
    # ["Domain", "Strategy"],
    # ["Domain", "Strategy2"],
    # ["Domain", "Strategy1", "Strategy2"],
    # ["Domain", "Rational1"],
    # ["Domain", "Rational2"],
    # ["Domain", "Strategy1"],
    # ["Domain", "Rational1", "Strategy1"],
    # ["Strategy1", "Strategy2", "Rational1", "Rational2"],
    # ["Domain", "Strategy", "StrategyPartner"],
    ["Domain", "Strategy", "StrategyPartner", "Rational", "RationalPartner"],
    # ["Domain", "Strategy1"],
    # ["Domain", "Rational1", "Rational2"],
    # ["Domain", "Strategy2", "Rational1", "Rational2"],
]
PIVOT_DESIGNER = [
    # ["Domain"],
    # ["Strategy"],
    # ["Domain", "Strategy"],
    # ["Domain", "Strategy2"],
    # ["Domain", "Strategy1", "Strategy2"],
    # ["Domain", "Rational1"],
    # ["Domain", "Rational2"],
    # ["Domain", "Strategy1"],
    # ["Domain", "Rational1", "Strategy1"],
    # ["Strategy1", "Strategy2", "Rational1", "Rational2"],
    # ["Domain", "Strategy1", "Strategy2"],
    ["Domain", "Strategy1", "Strategy2", "Rational1", "Rational2"],
    # ["Domain", "Strategy1"],
    # ["Domain", "Rational1", "Rational2"],
    # ["Domain", "Strategy2", "Rational1", "Rational2"],
]
BASES_AGENT = [
    ["Domain"],
    ["Strategy"],
    # ["Domain", "Strategy"],
    # ["Domain", "Strategy2"],
    # ["Domain", "Strategy1", "Strategy2"],
    # ["Domain", "Rational1"],
    # ["Domain", "Rational2"],
    # ["Domain", "Strategy1"],
    ["Domain", "Rational", "Strategy"],
    # ["Strategy1", "Strategy2", "Rational1", "Rational2"],
    # ["Domain", "Strategy1", "Strategy2"],
    # ["Domain", "Strategy1", "Strategy2", "Rational1", "Rational2"],
    # ["Domain", "Strategy1"],
    # ["Domain", "Rational1", "Rational2"],
    # ["Domain", "Strategy2", "Rational1", "Rational2"],
]
BASES_DESIGNER = [
    ["Domain"],
    ["Strategy"],
    ["Strategy1", "Strategy2"],
    ["Domain", "Strategy1", "Strategy2"],
    ["Domain", "Strategy1", "Strategy2", "Rational1", "Rational2"],
]

OPPORDER = ["Low", "Medium", "High", "Extreme"]
DIFFORDER = ["Few", "Some", "Many", "All"]

METRICS = dict(
    designer=[
        "DesignerScore",
        "Privacy",
        "Optimality",
        "Completeness",
        "Fairness",
        "Welfare",
        "Advantage",
        "Time",
        "Rounds",
        "Speed",
        "Uniqueness",
    ],
    agent=["AgentScore", "Privacy", "Advantage", "AdvantagePartner"],
)
TEST_METRICS = METRICS
BAR_METRICS = dict(
    designer=[
        "DesignerScore",
        "Speed",
        "Uniqueness",
    ],
    agent=["AgentScore", "Privacy", "Advantage", "AdvantagePartner"],
)
# metrics = ["DesignerScore"]
TWO_SIDED = []
LESS = ["Privacy"]
MIN_METRICS = ["Time", "Rounds", "IRUB"]
DESIGNER_STATS = (
    "DesignerScore",
    "Welfare",
    "Optimality",
    "Completeness",
    "Fairness",
    "N_Fairness",
    "K_Fairness",
    "O_K_Fairness",
    "O_N_Fairness",
    "Speed",
    "Rounds",
    "Uniqueness",
)
AGENT_STATS = ("AgentScore", "Privacy", "Advantage", "AdvantagePartner")
DETAILED_STATS = (OPPOSITION, DIFFICULTY, "Size")
MAX_X_AXIS = 30
LOG_METRICS = ["Rounds", "Time"]

AGENT_COL_MAP = dict(
    Advantage="$A_a$", Partner="$A_p$", Privacy="P", Score="$\mathbb{S}_a$"
)
DATA_COL_MAP = dict(
    Optimality="$O_1$",
    Completeness="C",
    Fairness="$F_1$",
    Welfare="$W_1$",
    Score="$\mathbb{S}_d$",
)

AGENT_COLS = [
    AGENT_COL_MAP.get(_, _) for _ in ["Advantage", "Partner", "Privacy", "Score"]
]
DATA_COLS = [
    DATA_COL_MAP.get(_, _)
    for _ in [
        # "Rationality",
        "Completeness",
        "Optimality",
        "Fairness",
        "Welfare",
        "Score",
    ]
]


def update_categories(data):
    for k in data.columns:
        if data[k].dtype != "category":
            continue
        data[k] = data[k].cat.remove_unused_categories()
    return data


X = (0.1, 0.2, 0.4, 0.8, 1.0, 2.0, 4.0, 8.0)
xs = {
    "2010": (0.1, 0.2, 0.4, 0.8, 1.0, 2.0, 4.0, 8.0),
}


def rational(os, ufuns):
    n = 0
    for outcome in os.enumerate():
        if all(not ufun.is_worse(outcome, None) for ufun in ufuns):
            n += 1
    return round(n / os.cardinality, 1)


def plot_hists(
    bases,
    metric,
    mech,
    df,
    splitter=None,
    hists_only=True,
    improvement=True,
    relative=False,
    with_title=False,
    move_legend_up=MOVE_LEGEND_UP,
    close=False,
    relative_log=True,
):
    if splitter:
        vals = df[splitter].unique()
        for v in vals:
            succeeded = plot_hists(
                bases=bases,
                metric=metric,
                mech=mech,
                splitter=None,
                df=df.loc[df[splitter] == v, :],
                hists_only=True,
                with_title=False,
                move_legend_up=move_legend_up,
                close=close,
            )
            if not succeeded:
                print(
                    f"[red]Hist Error[/red] Cannot plot histogram with splitter {splitter} on value {v} because there are no TAU runs"
                )
                continue
            if with_title:
                plt.title(f"{metric} for {splitter}: {v}")
            if close:
                plt.close()
        return
    if isinstance(bases, str):
        bases = [bases]
    else:
        bases = list(bases)
    bases_name_added = False
    if len(bases) > 1:
        bases_name = "-".join(bases)
        df[bases_name] = df[bases[0]].astype(str)
        for bb in bases[1:]:
            df[bases_name] += df[bb].astype(str)  # type: ignore
        df[bases_name] = df[bases_name].astype("category")
        bases = [bases_name]
    else:
        bases_name = bases[0]
    x = (
        df.groupby(bases + [mech])[[metric]]
        .mean()
        .reset_index()
        .pivot_table(values=metric, index=bases_name, columns=mech, observed=False)
        .reset_index()
    )
    mm = "Improvement" if improvement else "Loss"
    if "TAU" not in x.columns:
        if bases_name_added:
            x = x.drop(columns=(bases_name,))
        return False
    for col in x.columns:
        if col in bases + [mech, "TAU"]:
            continue
        dst = f"TAU {mm} over {col}"
        x[dst] = x["TAU"] - x[col]
        if relative:
            x.loc[x[col] > 0.0000001, dst] = (
                x.loc[x[col] > 0.0000001, dst] / x.loc[x[col] > 0.0000001, col]
            )
        if not hists_only:
            plt.figure()
            ax = sns.barplot(data=x, x=bases_name, y=dst, errorbar="se")
            if len(x[bases].unique()) > 30:
                ax.set_xticks([], color="white")  # type: ignore
            else:
                plt.xticks(rotation=90)
            if metric in LOG_METRICS or (relative and relative_log):
                plt.yscale("log")
            if with_title:
                plt.title(metric)
            if close:
                plt.close()

    plt.figure()
    colors = sns.color_palette()
    i = 0
    plt.axvline(x=0, color="red", linestyle=":")
    for col in x.columns:
        if not col.startswith(f"TAU {mm}"):
            continue
        ax = sns.histplot(data=x, x=col, kde=True, label=col)  # , align="edge")
        plt.axvline(x=x[col].mean(), color=colors[i])
        plt.xlabel("")
        if move_legend_up:
            plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1))
        else:
            plt.legend()
        if metric in LOG_METRICS or (relative and relative_log):
            plt.xscale("log")
        if with_title:
            plt.title(metric)

        i += 1
    if close:
        plt.close()
    if bases_name_added:
        x = x.drop(columns=(bases_name,))
    return True


def process(
    # dataset: Literal["final", "2010", "2011", "2012", "2013", "2015", "2016"] = "final",
    dataset: str = "final",
    years: tuple[int] = tuple(),
    no_adapters: bool = True,
    rename_cab: bool = False,
    tau_pure: bool = True,
    tables: bool = True,
    remove_war: bool = True,
    with_agreements_only: bool = False,
    remove_negative_advantage: bool = False,
    no_cabwar: bool = False,
    use_average: bool = True,
    remove_incomplete_domains: bool = True,
    implicit_failures: bool = False,
    failures: bool = False,
    tests: bool = True,
    scatter: bool = True,
    bars: bool = True,
    verbose: bool = False,
    name_stem="",
    multilateral: bool = True,
    bilateral: bool = True,
    privacy_factor: float = 1,
    add_opposition: bool = True,
    hists: bool = True,
    hist_details: bool = True,
    score_bars: bool = True,
    weight_effect: bool = True,
    experiment_results_path: Path = DATA_LOC,
    scenarios_path: Path = SCENARIOS_LOC,
    test_col: str = "",
    fill_nas: bool = True,
    drop_nas: bool = True,
    save_latex: bool = True,
    alternative: str = "greater",
    extra_stats: bool = False,
    relative: bool = False,
    optimal_on_agreement_only: bool = True,
    welfare_on_agreement_only: bool = True,
    fair_on_agreement_only: bool = True,
) -> dict[str, pd.DataFrame]:
    if not test_col:
        test_col = "Mechanism" if no_cabwar else "Condition"
    experiment_results_path = Path(experiment_results_path)
    scenarios_path = Path(scenarios_path)
    if not experiment_results_path.exists():
        print(f"Experiment results path given {experiment_results_path} does not exist")
        return dict()
    if not scenarios_path.exists() and add_opposition:
        print(f"Scenarios path given {scenarios_path} does not exist")
        return dict()
    if dataset not in VALID_DATASETS:
        print(
            f"{dataset} is not a valid dataset: Valid values are: all, any of {VALID_DATASETS}"
        )
    peryear = not dataset.startswith("final")
    controlled_only, original_only = not peryear, peryear
    remove_irrational_agents = peryear
    filename = (
        f"{dataset}/{dataset}.csv"
        if dataset.startswith("final")
        else f"y{dataset}/y{dataset}.csv"
    )
    figbasename = filename.split("/")[-1].replace(".csv", "")
    if "final" in filename and figbasename.startswith("y"):
        figbasename = f"final/only{figbasename}"
    files = [Path(experiment_results_path) / filename]
    data, agents = read_data(
        files,
        implicit_failures=implicit_failures,
        failures=failures,
        remove_incomplete_domains=remove_incomplete_domains,
        min_trials=1,
        max_trials=10,
    )
    for c in ["Strategy", "Strategy1", "Strategy2"]:
        data[c] = data[c].astype(str)
    data.loc[data.Strategy1 == data.Strategy2, "Strategy"] = data.loc[
        data.Strategy1 == data.Strategy2, "Strategy1"
    ]
    for c in ["Strategy", "Strategy1", "Strategy2"]:
        data[c] = data[c].astype("category")
    data = data.rename(columns=dict(Difficulty=DIFFICULTY))
    agents = agents.rename(columns=dict(Difficulty=DIFFICULTY))
    if privacy_factor is not None:
        data.AgentScore = (data.Advantage + privacy_factor * data.Privacy) / (
            privacy_factor + 1
        )
        agents.AgentScore = (agents.Advantage + privacy_factor * agents.Privacy) / (
            privacy_factor + 1
        )

    f"{files[0].stem}/" if files[0].stem != "final" else "final/"

    n_original, n_agents_original = len(data), len(agents)
    if not multilateral:
        data = data.loc[~data.Year.isin(MULTILATERAL_YEARS), :]
    if not bilateral:
        data = data.loc[~data.Year.isin(BILATERAL_YEARS), :]
    if years:
        data = data.loc[data.Year.isin(years), :]
        if verbose:
            print(f"Data: {len(data)}, Agents: {len(agents)} for years: {years}")

    if controlled_only:
        data = data.loc[data.Controlled, :]
        agents = agents.loc[agents.Controlled, :]
        if verbose:
            print(f"Data: {len(data)}, Agents: {len(agents)} controlled")
    if original_only:
        data = data.loc[~data.Controlled, :]
        agents = agents.loc[~agents.Controlled, :]
        if verbose:
            print(f"Data: {len(data)}, Agents: {len(agents)} original")
    if with_agreements_only:
        data = data.loc[data.succeeded, :]
        agents = agents.loc[agents.succeeded, :]
        if verbose:
            print(f"Data: {len(data)}, Agents: {len(agents)} with agreements")
    # if verbose:
    #     print(data.groupby("Mechanism").size())
    if tau_pure:
        n = len(data)
        data.Strategy = data.Strategy.astype(str)
        data.Strategy1 = data.Strategy1.astype(str)
        data = data.loc[
            (data.Mechanism != "TAU") | (data.Strategy == data.Strategy1), :
        ]
        data = refresh_values(data)
        # assert "TAU" in data.Mechanism.unique()
        data.Strategy = data.Strategy.astype("category")
        data.Strategy1 = data.Strategy1.astype("category")

        agents.Strategy = agents.Strategy.astype(str)
        agents.StrategyPartner = agents.StrategyPartner.astype(str)
        agents = agents.loc[
            (agents.Mechanism != "TAU") | (agents.Strategy == agents.StrategyPartner), :
        ]
        agents.Mechanism = agents.Mechanism.cat.remove_unused_categories()
        # assert "TAU" in agents.Mechanism.unique()
        agents.Strategy = agents.Strategy.astype("category")
        agents.StrategyPartner = agents.StrategyPartner.astype("category")

        if verbose:
            print(
                f"TAU Pure: Removed {n - len(data)} records Remaining {len(data)} records"
            )
            print(f"Data: {len(data)}, Agents: {len(agents)} Pure TAU")
            # print(data.groupby("Mechanism").size())
    if remove_war:
        n = len(data)
        data = data.loc[((data.Strategy1 != "WAR") & (data.Strategy2 != "WAR")), :]
        data = refresh_values(data)
        agents = agents.loc[
            ((agents.Strategy != "WAR") & (agents.StrategyPartner != "WAR")), :
        ]
        agents = refresh_values(agents)
        # assert "TAU" in data.Mechanism.unique()
        if verbose:
            print(
                f"Remove WAR: Removed {n - len(data)} records Remaining {len(data)} records"
            )
            print(f"Data: {len(data)}, Agents: {len(agents)} not WAR")
            # print(data.groupby("Mechanism").size())

    if no_cabwar:
        data = data.loc[
            (~data.Strategy.str.contains("CAB")) & (~data.Strategy.str.contains("WAR")),
            :,
        ]
        agents = agents.loc[
            (~agents.Strategy.str.contains("CAB"))
            & (~agents.Strategy.str.contains("WAR"))
            & (~agents.StrategyPartner.str.contains("CAB"))
            & (~agents.StrategyPartner.str.contains("WAR")),
            :,
        ]
        if verbose:
            print(f"Data: {len(data)}, Agents: {len(agents)} not CAB/WAR")
            # print(data.groupby("Mechanism").size())
    if remove_irrational_agents:
        # IRRATIONAL_SECOND = tuple()
        data = data.loc[
            (~data.Strategy2.isin(IRRATIONAL_SECOND))
            #                | (data.RationalFraction > 0.95)
            | (~data.Controlled)
            | (data.Advantage2 >= 1e-4),
            :,
        ]
        agents = agents.loc[
            (~agents.Strategy.isin(IRRATIONAL_SECOND))
            | (agents.Starting)
            #                | (agents.RationalFraction > 0.95)
            | (~agents.Controlled)
            | (agents.Advantage >= 1e-4),
            :,
        ]
        if verbose:
            print(
                f"Data: {len(data)}, Agents: {len(agents)} avoiding irrational second agents"
            )
            # print(data.groupby("Mechanism").size())
    if rename_cab:
        for col in (
            "Strategy",
            "Strategy1",
            "Strategy2",
            "StrategyPartner",
            "Condition",
        ):
            n = len(data)
            for df in (data, agents):
                if col not in df.columns:
                    continue
                df[col] = df[col].astype(str)
                x = df.loc[df[col].str.contains("CAB"), col].str.replace("CAB", "SCS")
                assert len(x), f"{col} collapsed when trying to rename CAB"
                df.loc[df[col].str.contains("CAB"), col] = x
                df[col] = df[col].astype("category")
            data = refresh_values(data)
            agents = refresh_values(agents)
            # assert "TAU" in data.Mechanism.unique()
            if verbose:
                print(
                    f"Renaming CAB in {col}: Removed {n - len(data)} records Remaining {len(data)} records"
                )
                print(f"Data: {len(data)}, Agents: {len(agents)} CAB -> SCS")
                # print(data.groupby("Mechanism").size())
    if verbose:
        print(f"Before Refreshing: {len(data)}, Agents: {len(agents)}")
    data = refresh_values(data)
    agents = refresh_values(agents)
    if verbose:
        print(f"After Refreshing: {len(data)}, Agents: {len(agents)}")
    data.Type = data.Type.cat.remove_unused_categories()
    data.Strategy = data.Strategy.cat.remove_unused_categories()
    data.Strategy1 = data.Strategy1.cat.remove_unused_categories()
    data.Strategy2 = data.Strategy2.cat.remove_unused_categories()
    data["Speed"] = 1 / data["Time"]
    agents["Speed"] = 1 / agents["Time"]

    # check for cases with negative advantage. Should find none
    dd = data.loc[
        ~((data.Advantage1 >= 0) & (data.Advantage2 >= 0)),
        [
            "Mechanism",
            "Strategy",
            "Year",
            "Domain",
            "Advantage1",
            "Advantage2",
            "agreement_utils",
            "reserved0",
            "reserved1",
            "Rational1",
            "Rational2",
            "Strategy1",
            "Strategy2",
            "Outcomes",
        ],
    ]
    dd = update_categories(dd)
    if len(dd):
        # print(f"Negative advantage in {len(dd)} cases")
        # for col in ["Mechanism", "Domain", "Strategy", "Rational2", "Rational1"]:
        #     x = dd.groupby([col]).size()
        #     x = x[x > 0]
        # print(x)
        dd = dd[
            [
                "Mechanism",
                "Year",
                "Domain",
                "Rational1",
                "Rational2",
                "Strategy1",
                "Strategy2",
                "Outcomes",
            ]
        ].reset_index(None)
        dd.Mechanism = dd.Mechanism.cat.rename_categories(
            {"AOP($n_o$)": "AOr", "AOP(1min)": "AOt", "TAU": "TAU0"}
        )
        # if verbose:
        #     print(dd)
        dd.to_csv(Path.cwd().parent.parent / "negative_advantage.csv", index=False)
    if remove_negative_advantage:
        data = data.loc[(data.Advantage1 >= 0) & (data.Advantage2 >= 0), :]

    data["Speed (Relative)"] = 1 / data["Time"]
    # data[QUALITY_PRIVACY] = data.Quality * data.Privacy
    data[STRATEGY_TYPE] = "AOP-TAU"
    data.loc[
        (data.Strategy1.isin(TAUNATIVE)) & (data.Strategy2.isin(TAUNATIVE)),
        STRATEGY_TYPE,
    ] = "TAU Native"
    data.loc[
        (~data.Strategy1.isin(TAUNATIVE)) & (~data.Strategy2.isin(TAUNATIVE)),
        STRATEGY_TYPE,
    ] = "AOP Native"
    data[STRATEGY_TYPE] = data[STRATEGY_TYPE].astype("category")

    agents["Speed (Relative)"] = 1 / agents["Time"]
    agents[STRATEGY_TYPE] = "AOP-TAU"
    agents.loc[(agents.Strategy.isin(TAUNATIVE)), STRATEGY_TYPE] = "TAU Native"
    agents.loc[(~agents.Strategy.isin(TAUNATIVE)), STRATEGY_TYPE] = "AOP Native"
    agents[STRATEGY_TYPE] = agents[STRATEGY_TYPE].astype("category")

    if no_adapters:
        data = data.loc[
            ~(
                (data[STRATEGY_TYPE].str.startswith("AOP"))
                & data.Mechanism.str.startswith("TAU")
            ),
            :,
        ]
        agents = agents.loc[
            ~(
                (agents[STRATEGY_TYPE].str.startswith("AOP"))
                & agents.Mechanism.str.startswith("TAU")
            ),
            :,
        ]
    data.Type = data.Type.cat.remove_unused_categories()
    data.Strategy = data.Strategy.cat.remove_unused_categories()
    data.Strategy1 = data.Strategy1.cat.remove_unused_categories()
    data.Strategy2 = data.Strategy2.cat.remove_unused_categories()
    data[STRATEGY_TYPE] = data[STRATEGY_TYPE].cat.remove_unused_categories()
    if verbose:
        data.groupby(STRATEGY_TYPE).count()

    # print(data.loc[data.Mechanism == "TAU", "Strategy"].unique())

    data["Advantage"] = (data.Advantage1 + data.Advantage2) / 2
    data["Optimality x Completeness"] = data.Score
    data["Overall Score"] = data.Advantage * data.DesignerScore * data.Speed
    data["Score"] = data.Advantage * data.DesignerScore
    data["Designer"] = data["DesignerScore"]
    data["Agent"] = data["Advantage"]

    if optimal_on_agreement_only:
        data.loc[~data.succeeded, "Optimality"] = float("nan")
    if welfare_on_agreement_only:
        data.loc[~data.succeeded, "Welfare"] = float("nan")
    if fair_on_agreement_only:
        for c in data.columns:
            if "Fairness" in c:
                data.loc[~data.succeeded, c] = float("nan")

    print(
        f"Read {n_original} negotiation records ({n_agents_original} agent specific records)\n"
        f"Will use {len(data)} negotiation records ({len(agents)} agent specific records)\n"
        f"{len(data.Domain.unique())} domains, {len(data.Strategy.unique())} strategy combinations, {len(agents.Strategy.unique())} strategies\n"
    )
    print("Final records per mechanism: data")
    print(data.groupby("Mechanism")["Agent"].count().reset_index())
    if verbose:
        print("Final records per strategy: data")
        print(agents.groupby("Strategy")["Agent"].count().reset_index())
    agents["Partner"] = agents["AdvantagePartner"]

    tbls = dict()
    if tables:
        data["Rationality"] = 1.0 - ((data["Advantage"] < 0) & (data.succeeded)).astype(
            int
        )
        data["Score"] = data["DesignerScore"]
        data = data.rename(columns=DATA_COL_MAP)
        agents["AgentScore"] = (
            0.6 * agents["Advantage"]
            + 0.25 * agents["Privacy"]
            + 0.15 * agents["AdvantagePartner"]
        )
        agents["Score"] = agents["AgentScore"]
        agents = agents.rename(columns=AGENT_COL_MAP)
        NTOP, NBOTTOM = 3, 2
        for df, cols, name in [
            (agents, AGENT_COLS, "agents"),
            (data, DATA_COLS, "designer"),
        ]:
            df.Strategy = df.Strategy.str.replace("Agent", "")
            tbl = (
                df.groupby("Strategy")[cols]
                .mean()
                .nlargest(NTOP, cols[-1])
                .sort_values(by=cols[-1], ascending=False)
                .reset_index()
            )
            if NBOTTOM > 0:
                tbl2 = (
                    df.groupby("Strategy")[cols]
                    .mean()
                    .nsmallest(NBOTTOM, cols[-1])
                    .sort_values(by=cols[-1], ascending=False)
                    .reset_index()
                )
                tbl = pd.concat((tbl, tbl2), ignore_index=True)
            tbl = tbl.fillna(0.0)
            tbl.loc[tbl.Strategy.str.len() < 3, "Strategy"] = (
                tbl.loc[tbl.Strategy.str.len() < 3, "Strategy"] + "Agent"
            )
            for k, v in dict(
                IAMhaggler2011="IAMhaggler",
                AgentAgent="Agent",
                AgentAgentAgent="Agent",
            ).items():
                tbl.Strategy = tbl.Strategy.str.replace(k, v)
            tbl["Year"] = int(dataset[1:]) + 2000
            tbl = tbl[["Year"] + [_ for _ in tbl.columns if _ != "Year"]]
            # print(tbl)
            tbls[name] = tbl
        return tbls
    return dict()


def main(
    # dataset: Literal["final", "2010", "2011", "2012", "2013", "2015", "2016"] = "final",
    dataset: str = "final",
    name_stem: str = "",
    year: list[int] = [],
    adapters: bool = False,
    rename_cab: bool = False,
    tau_pure: bool = False,
    remove_war: bool = True,
    with_agreements_only: bool = False,
    remove_negative_advantage: bool = False,
    cabwar: bool = False,
    use_average: bool = True,
    remove_incomplete_domains: bool = False,
    implicit_failures: bool = False,
    failures: bool = False,
    tests: bool = False,
    scatter: bool = False,
    tables: bool = True,
    optimal_on_agreement_only: bool = True,
    welfare_on_agreement_only: bool = True,
    fair_on_agreement_only: bool = True,
    bars: bool = True,
    multilateral: bool = True,
    bilateral: bool = True,
    add_opposition: bool = False,
    hists: bool = False,
    hist_details: bool = False,
    score_bars: bool = True,
    weight_effect: bool = False,
    experiment_results_path: Path = DATA_LOC,
    privacy_factor: float = 1,
    scenarios_path=SCENARIOS_LOC,
    test_col: str = "",
    fill_nas: bool = True,
    drop_nas: bool = True,
    save_latex: bool = True,
    alternative: str = "greater",
    relative: bool = False,
    verbose: bool = False,
    precision: int = 2,
):
    print(f"Working for dataset {dataset}")
    print(f"Will get results from {experiment_results_path}")
    print(f"Will get scenario information from {scenarios_path}")
    if dataset not in VALID_DATASETS and dataset != "all":
        print(
            f"{dataset} is not a valid dataset: Valid values are: all, any of {VALID_DATASETS}"
        )
    if dataset == "all":
        records = defaultdict(list)
        for d in VALID_DATASETS_ORDERED:
            print(f"Working for dataset {d}")
            int(d)
            result = process(
                dataset=d,
                no_adapters=not adapters,
                rename_cab=rename_cab,
                tau_pure=tau_pure,
                remove_war=remove_war,
                with_agreements_only=with_agreements_only,
                remove_negative_advantage=remove_negative_advantage,
                no_cabwar=not cabwar,
                use_average=use_average,
                remove_incomplete_domains=remove_incomplete_domains,
                implicit_failures=implicit_failures,
                failures=failures,
                name_stem=name_stem,
                years=tuple(year),
                multilateral=multilateral,
                bilateral=bilateral,
                privacy_factor=privacy_factor,
                add_opposition=add_opposition,
                hists=hists,
                hist_details=hist_details,
                score_bars=score_bars,
                weight_effect=weight_effect,
                experiment_results_path=experiment_results_path,
                scenarios_path=scenarios_path,
                test_col=test_col,
                fill_nas=fill_nas,
                drop_nas=drop_nas,
                save_latex=save_latex,
                alternative=alternative,
                relative=relative,
                verbose=verbose,
            )
            for k, v in result.items():
                records[k].append(v)

    else:
        records = process(
            dataset=dataset,
            no_adapters=not adapters,
            rename_cab=rename_cab,
            tau_pure=tau_pure,
            remove_war=remove_war,
            with_agreements_only=with_agreements_only,
            remove_negative_advantage=remove_negative_advantage,
            no_cabwar=not cabwar,
            use_average=use_average,
            remove_incomplete_domains=remove_incomplete_domains,
            implicit_failures=implicit_failures,
            failures=failures,
            tests=tests,
            scatter=scatter,
            bars=bars,
            name_stem=name_stem,
            years=tuple(year),
            multilateral=multilateral,
            bilateral=bilateral,
            privacy_factor=privacy_factor,
            add_opposition=add_opposition,
            hists=hists,
            hist_details=hist_details,
            score_bars=score_bars,
            weight_effect=weight_effect,
            experiment_results_path=experiment_results_path,
            scenarios_path=scenarios_path,
            test_col=test_col,
            fill_nas=fill_nas,
            drop_nas=drop_nas,
            save_latex=save_latex,
            alternative=alternative,
            relative=relative,
            verbose=verbose,
            optimal_on_agreement_only=optimal_on_agreement_only,
            welfare_on_agreement_only=welfare_on_agreement_only,
            fair_on_agreement_only=fair_on_agreement_only,
            tables=tables,
        )
    for k, tbl in records.items():
        if not isinstance(tbl, pd.DataFrame):
            tbl = pd.concat(tbl, ignore_index=True)
        final_name = BASE / f"{k}.tex"
        Path(final_name).parent.mkdir(exist_ok=True, parents=True)
        # styler = tbl.style.highlight_max(
        #     axis=0,
        #     props="bfseries: ;",
        #     # float_format=f"{{:0.{precision}f}}".format if precision > 0 else None,
        # )
        columns = AGENT_COLS if k.startswith("agent") else DATA_COLS
        styler = tbl.style.hide(axis="index").format(
            f"{{:0.{precision}f}}", subset=columns
        )

        styler.to_latex(
            final_name,
            hrules=True,
            # escape=False,
        )
        print(tbl)


if __name__ == "__main__":
    typer.run(main)
