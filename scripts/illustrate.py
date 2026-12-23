"""Generate the graphical abstract, plates, evidence figures and registry from measured JSON."""

from __future__ import annotations

import json
import math
import shutil
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle, Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"
DPI = 180

INK = "#0d2542"
MUTED = "#465d70"
RULE = "#ccd7de"
WHITE = "#ffffff"
EDITION = json.loads((ROOT / "scripts/edition.json").read_text())
BLUE = EDITION["color"]
LIGHTBLUE = EDITION["light"]
TEAL = "#006e69"
ORANGE = "#ae4b16"
PALE_BLUE = "#edf1fb"
PALE_TEAL = "#e7f2f1"
PALE_ORANGE = "#f9efe8"

PILOT = json.loads((ROOT / "evidence/pilot.json").read_text())
ROBUST = json.loads((ROOT / "evidence/robustness.json").read_text())
EXT = json.loads((ROOT / "evidence/extension.json").read_text())
GEN = json.loads((ROOT / "evidence/generative.json").read_text())
PUBLIC = json.loads((ROOT / "evidence/public-summary.json").read_text())
VALID = json.loads((ROOT / "evidence/validation-summary.json").read_text())
PRIMARY = json.loads((ROOT / "evidence/primary.json").read_text())
SECOND = json.loads((ROOT / "evidence/second.json").read_text())
EXPL_P = json.loads((ROOT / "exploratory/primary.json").read_text())
EXPL_S = json.loads((ROOT / "exploratory/second.json").read_text())
DESIGN_P = json.loads((ROOT / "studies/primary/design.json").read_text())
DESIGN_S = json.loads((ROOT / "studies/second/design.json").read_text())
PUBLICATION = json.loads((ROOT / "publication.json").read_text())
MEASUREMENTS = json.loads((ROOT / "data/measurements.json").read_text())


def fmt(value: float, digits: int = 4) -> str:
    s = format(value, f".{digits}g")
    return s.replace("-", "−")


def signed(value: float, digits: int = 4) -> str:
    if value == 0:
        return "0"
    s = fmt(value, digits)
    return s if s.startswith("−") else "+" + s


def num0(value: float) -> str:
    return "0" if value == 0 else fmt(value)


def apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": RULE,
            "xtick.color": MUTED,
            "ytick.color": INK,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": True,
            "axes.grid": False,
            "figure.facecolor": WHITE,
            "axes.facecolor": WHITE,
            "savefig.facecolor": WHITE,
        }
    )


def save(fig, name: str, dpi: int = DPI) -> Path:
    path = FIG / name
    fig.savefig(path, facecolor=WHITE, dpi=dpi)
    plt.close(fig)
    with Image.open(path) as image:
        rgb = image.convert("RGB")
    if rgb.getpixel((0, 0)) != (255, 255, 255):
        raise ValueError(f"Non-white corner in {name}")
    rgb.save(path)
    return path


def canvas(figsize, xlim=(0, 1), ylim=(0, 1)):
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def header(ax, right: str, title: str, subtitle: str | None = None) -> None:
    ax.plot([0.045, 0.955], [0.968, 0.968], color=BLUE, lw=2.4, solid_capstyle="butt")
    ax.text(
        0.045,
        0.94,
        f"GNN  /  {EDITION['series'].upper()}  /  {EDITION['id']}",
        color=BLUE,
        fontsize=9.5,
        fontweight="bold",
        va="center",
    )
    ax.text(0.955, 0.94, right, color=MUTED, fontsize=9.5, ha="right", va="center")
    ax.text(0.045, 0.875, title, color=INK, fontsize=21, fontweight="bold", va="center")
    if subtitle:
        ax.text(0.045, 0.833, subtitle, color=MUTED, fontsize=11, va="center")


def footer(ax, text: str, label: str = "TAKEAWAY") -> None:
    ax.plot([0.045, 0.955], [0.155, 0.155], color=RULE, lw=1.2)
    ax.text(0.045, 0.128, label, color=BLUE, fontsize=8.2, fontweight="bold", va="center")
    wrapped = textwrap.fill(text, 104)
    lines = wrapped.splitlines()
    if len(lines) > 3:
        raise ValueError(f"Footer too long: {text}")
    for i, line in enumerate(lines):
        ax.text(0.045, 0.096 - i * 0.032, line, color=INK, fontsize=9.8, va="center")


def panel_spec(index: int) -> dict:
    return PILOT["panels"][index - 1]


def plate_caption(index: int) -> str:
    base = panel_spec(index)["caption"].strip()
    if index == 1:
        v = PILOT["alpha_variance"]
        labels = panel_spec(1)["labels"]
        values = {k: v[k] for k in labels}
        detail = (
            f" Posterior variance of alpha's target effect in squared effect units; lower is better. "
            f"History-only baseline {fmt(values['History only'])}, reanalysis {fmt(values['Reanalysis'])}, "
            f"fresh sample {fmt(values['Fresh sample'])}, target assessment {fmt(values['Target assessment'])}; "
            f"{len(PILOT['design']['claims'])} claims, {len(PILOT['design']['labs'])} labs, "
            f"{len(PILOT['design']['cohorts'])} cohorts, budget {PILOT['design']['budget']}."
        )
        return base + detail
    if index == 2:
        m = PILOT["pilot"]["means"]
        d1 = PILOT["pilot"]["fixed_minus_independent"]["mean_negative_log_density"]
        d2 = PILOT["pilot"]["adaptive_minus_fixed"]["mean_negative_log_density"]
        detail = (
            f" Means over {len(PILOT['pilot']['seeds'])} matched worlds and "
            f"{len(PILOT['design']['claims'])} claims per world in nats per claim; lower is better. "
            f"Fixed minus independent {fmt(d1['mean'])} (SE {fmt(d1['world_se'])}); "
            f"adaptive minus fixed +{fmt(d2['mean'])} (SE {fmt(d2['world_se'])})."
        )
        return base + detail
    if index == 3:
        m = PILOT["pilot"]["means"]
        n_worlds = len(PILOT["pilot"]["seeds"])
        n_claims = len(PILOT["design"]["claims"])
        detail = (
            f" Each dot is one of {n_worlds} matched worlds, repeated values are stacked and labelled n=count, "
            f"and marginal coverage averages over "
            f"{n_claims} claims ({n_worlds * n_claims} claim-world intervals); nominal 0.90 is dashed. "
            f"Means: independent {fmt(m['independent']['coverage90'], 3)}, "
            f"fixed {fmt(m['fixed']['coverage90'], 3)}, adaptive {fmt(m['adaptive']['coverage90'], 3)}."
        )
        return base + detail
    if index == 4:
        m = PILOT["equal_spend"]["means"]
        c = PILOT["equal_spend"]["fresh_minus_reanalysis"]["mean_negative_log_density"]
        fresh_wins = robust_contrast("Fresh - reanalysis")["worlds_favoring_left"]
        total = len(PILOT["equal_spend"]["worlds"]["One fresh sample"])
        detail = (
            f" Means: three reanalyses {fmt(m['Three reanalyses']['mean_negative_log_density'])} and "
            f"one fresh alpha sample {fmt(m['One fresh sample']['mean_negative_log_density'])} nats per claim; "
            f"paired fresh-minus-reanalysis difference {fmt(c['mean'])} (SE {fmt(c['world_se'])}); "
            f"fresh wins {fresh_wins} of {total} matched worlds. Both spend 3 units; lower is better."
        )
        return base + detail
    raise ValueError(index)


def plate_alt(index: int) -> str:
    if index == 1:
        v = PILOT["alpha_variance"]
        return (
            f"Horizontal lollipop chart of alpha target-effect variance in squared effect units: "
            f"history only {fmt(v['History only'])} (dashed baseline), reanalysis {fmt(v['Reanalysis'])}, "
            f"fresh sample {fmt(v['Fresh sample'])}, target assessment {fmt(v['Target assessment'])}. "
            f"Fixture design: {len(PILOT['design']['claims'])} claims, {len(PILOT['design']['labs'])} labs, "
            f"{len(PILOT['design']['cohorts'])} cohorts, budget {PILOT['design']['budget']}; lower is better."
        )
    if index == 2:
        m = PILOT["pilot"]["means"]
        n = len(PILOT["pilot"]["seeds"])
        return (
            f"Paired world lines and mean markers for predictive log loss in nats per claim across "
            f"{n} matched worlds and {len(PILOT['design']['claims'])} claims: independent "
            f"{fmt(m['independent']['mean_negative_log_density'])}, fixed {fmt(m['fixed']['mean_negative_log_density'])}, "
            f"adaptive {fmt(m['adaptive']['mean_negative_log_density'])}; lower is better."
        )
    if index == 3:
        m = PILOT["pilot"]["means"]
        return (
            f"Dot strip of marginal 90% interval coverage for {len(PILOT['pilot']['seeds'])} worlds and "
            f"{len(PILOT['design']['claims'])} claims per world: independent {fmt(m['independent']['coverage90'], 3)}, "
            f"fixed {fmt(m['fixed']['coverage90'], 3)}, adaptive {fmt(m['adaptive']['coverage90'], 3)}; "
            f"coincident values are stacked vertically with n=count labels; "
            f"dashed line marks nominal 0.90 coverage."
        )
    if index == 4:
        m = PILOT["equal_spend"]["means"]
        c = PILOT["equal_spend"]["fresh_minus_reanalysis"]["mean_negative_log_density"]
        return (
            f"Diverging bars of paired fresh-minus-reanalysis log-loss differences across "
            f"{len(PILOT['equal_spend']['worlds']['One fresh sample'])} matched worlds: mean difference "
            f"{fmt(c['mean'])} nats per claim (SE {fmt(c['world_se'])}), design means "
            f"{fmt(m['Three reanalyses']['mean_negative_log_density'])} for three reanalyses and "
            f"{fmt(m['One fresh sample']['mean_negative_log_density'])} for one fresh sample at 3 budget units each."
        )
    raise ValueError(index)


def robust_contrast(name: str) -> dict:
    table = {
        "Fixed vs pooled": "Fixed - independent",
        "Fixed vs adaptive": "Adaptive - fixed",
        "Fresh vs reanal.": "Fresh - reanalysis",
    }
    return ROBUST["contrasts"][table.get(name, name)]


def panel5_caption() -> str:
    base = ROBUST["panel"]["caption"].strip()
    contrasts = ROBUST["contrasts"]
    detail = (
        f" Minimum omissions across {len(ROBUST['contrasts']['Fixed - independent']['paired_worlds'])} paired worlds: fixed versus pooled "
        f"{contrasts['Fixed - independent']['minimum_omissions_to_erase']}, "
        f"fixed versus adaptive {contrasts['Adaptive - fixed']['minimum_omissions_to_erase']}, "
        f"fresh versus reanalysis {contrasts['Fresh - reanalysis']['minimum_omissions_to_erase']}."
    )
    return base + detail


def panel5_alt() -> str:
    contrasts = ROBUST["contrasts"]
    return (
        "Horizontal dot plot of minimum paired-world omissions needed to erase each log-loss lead over "
        f"{len(PILOT['pilot']['seeds'])} matched worlds: fixed minus independent {contrasts['Fixed - independent']['minimum_omissions_to_erase']} "
        f"(leave-one-out range {fmt(min(x['mean_difference'] for x in contrasts['Fixed - independent']['leave_one_out']))} "
        f"to {fmt(max(x['mean_difference'] for x in contrasts['Fixed - independent']['leave_one_out']))} nats per claim), "
        f"adaptive minus fixed {contrasts['Adaptive - fixed']['minimum_omissions_to_erase']} "
        f"(range {fmt(min(x['mean_difference'] for x in contrasts['Adaptive - fixed']['leave_one_out']))} to "
        f"{fmt(max(x['mean_difference'] for x in contrasts['Adaptive - fixed']['leave_one_out']))}), "
        f"fresh minus reanalysis {contrasts['Fresh - reanalysis']['minimum_omissions_to_erase']} "
        f"(range {fmt(min(x['mean_difference'] for x in contrasts['Fresh - reanalysis']['leave_one_out']))} to "
        f"{fmt(max(x['mean_difference'] for x in contrasts['Fresh - reanalysis']['leave_one_out']))})."
    )


def panel6_caption() -> str:
    base = EXT["plot"]["caption"].strip()
    b3 = EXT["budgets"][3]
    b4 = EXT["budgets"][4]
    detail = (
        f" Over {EXT['seed_range'][1] - EXT['seed_range'][0] + 1} matched histories "
        f"(seeds {EXT['seed_range'][0]}–{EXT['seed_range'][1]}); error bars show ±1.96 SE. "
        f"Zero-sharing regret peaks at ceiling {b3['budget']} ({fmt(b3['model_losses']['0']['mean'])}, "
        f"SE {fmt(b3['model_losses']['0']['se'])}); the largest reference increment is at ceiling "
        f"{b4['budget']} ({fmt(b4['increment']['mean'])}, SE {fmt(b4['increment']['se'])})."
    )
    return base + detail


def panel6_alt() -> str:
    budgets = EXT["budgets"]
    zero = ", ".join(
        f"ceiling {b['budget']}: regret {fmt(b['model_losses']['0']['mean'])} "
        f"(SE {fmt(b['model_losses']['0']['se'])})"
        for b in budgets
    )
    half = ", ".join(
        f"ceiling {b['budget']}: regret {fmt(b['model_losses']['0.5']['mean'])} "
        f"(SE {fmt(b['model_losses']['0.5']['se'])})"
        for b in budgets
    )
    return (
        f"Two-panel budget chart over {EXT['seed_range'][1] - EXT['seed_range'][0] + 1} matched histories: top bars show mean reference value increment by "
        "ceiling with ±1.96 SE error bars; bottom lines show allocation regret in effect units summed across "
        f"claims. Zero sharing: {zero}. Half sharing: {half}."
    )


def panel7_caption() -> str:
    base = PUBLICATION_CAPTION()
    h = GEN["phases"]["heldout"]
    c = h["contrast"]
    detail = (
        f" {h['n']} held-out worlds; error bars show ±1.96 SE. Paired adaptive-minus-fixed contrast "
        f"+{fmt(c['mean'])} (SE {fmt(c['se'])}; {c['favorable']} favorable, {c['ties']} ties, "
        f"{c['adverse']} adverse); higher is better."
    )
    return base + detail


def PUBLICATION_CAPTION() -> str:
    return (
        "Mean net deployment utility per world across the held-out worlds. Higher values are preferred. "
        "The first two rows form the paired comparison."
    )


def panel7_alt() -> str:
    h = GEN["phases"]["heldout"]
    s = h["scores"]
    c = h["contrast"]
    return (
        f"Dot plot with ±1.96 SE whiskers of mean held-out net deployment utility per world over {h['n']} "
        f"worlds: fixed {fmt(s['fixed']['mean'])} (SE {fmt(s['fixed']['se'])}), adaptive "
        f"{fmt(s['adaptive']['mean'])} (SE {fmt(s['adaptive']['se'])}), independent "
        f"{fmt(s['independent']['mean'])} (SE {fmt(s['independent']['se'])}), replanning "
        f"{fmt(s['replan']['mean'])} (SE {fmt(s['replan']['se'])}). Paired adaptive-minus-fixed difference "
        f"+{fmt(c['mean'])} (SE {fmt(c['se'])})."
    )


def paired_caption() -> str:
    p1 = PRIMARY["phases"]
    s1 = SECOND["phases"]
    vp = VALID["primary"]["phases"]
    vs = VALID["second"]["phases"]
    detail = (
        f" Squares are original paired worlds (development mechanism n={p1['mechanism']['summary']['n']}, "
        f"stress n={p1['stress']['summary']['n']} per study) and circles are independent validation labels "
        f"(n={vp['mechanism']['n']} per setting). Study I mechanism "
        f"{signed(p1['mechanism']['summary']['delta'])} (SE {fmt(p1['mechanism']['summary']['se'])}) original "
        f"versus {signed(vp['mechanism']['gain'][0])} (SE {fmt(vp['mechanism']['gain'][1])}) validation; "
        f"Study II stress {signed(s1['stress']['summary']['delta'])} "
        f"(SE {fmt(s1['stress']['summary']['se'])}) original versus "
        f"{signed(vs['stress']['gain'][0])} (SE {fmt(vs['stress']['gain'][1])}) validation."
    )
    return (
        "Mean paired differences between proposed and comparator policies under mechanism and stress "
        "settings; positive values favor the proposed rule and panels use separate scales. Whiskers "
        "extend 1.96 paired standard errors." + detail
    )


def paired_alt() -> str:
    p1 = PRIMARY["phases"]
    s1 = SECOND["phases"]
    vp = VALID["primary"]["phases"]
    vs = VALID["second"]["phases"]
    return (
        "Two-panel forest plot of paired policy differences with ±1.96 SE whiskers. Squares show original "
        f"{p1['mechanism']['summary']['n']}-world pairs and circles show {vp['mechanism']['n']}-label "
        f"independent validation pairs. Study I mechanism: {signed(p1['mechanism']['summary']['delta'])} "
        f"(SE {fmt(p1['mechanism']['summary']['se'])}) original and {signed(vp['mechanism']['gain'][0])} "
        f"(SE {fmt(vp['mechanism']['gain'][1])}) validation; Study I stress: "
        f"{signed(p1['stress']['summary']['delta'])} original and {signed(vp['stress']['gain'][0])} "
        f"validation. Study II mechanism: {signed(s1['mechanism']['summary']['delta'])} original and "
        f"{signed(vs['mechanism']['gain'][0])} validation; Study II stress: "
        f"{signed(s1['stress']['summary']['delta'])} (SE {fmt(s1['stress']['summary']['se'])}) original and "
        f"{signed(vs['stress']['gain'][0])} (SE {fmt(vs['stress']['gain'][1])}) validation."
    )


def evidence_caption() -> str:
    p = PUBLIC["studies"]["primary"]["phases"]
    s = PUBLIC["studies"]["second"]["phases"]
    return (
        "Alignment of paired policy gains across the original, independent-validation and prospective "
        "evidence layers for both studies. Points are mean paired gains with ±1.96 paired SE whiskers; "
        "panels use separate scales in each study's own utility unit and positive values favor the proposed "
        f"policy. Study I prospective mechanism {signed(p['mechanism']['gain'][0])} "
        f"(SE {fmt(p['mechanism']['gain'][1])}) and stress {num0(p['stress']['gain'][0])} "
        f"(SE {fmt(p['stress']['gain'][1])}, {p['stress']['ties']} ties); Study II prospective stress "
        f"{fmt(s['stress']['gain'][0])} (SE {fmt(s['stress']['gain'][1])}) and restored "
        f"{fmt(s['restored']['gain'][0])} (SE {fmt(s['restored']['gain'][1])}). "
        "Each layer uses separate labels; they are not pooled replications of one population."
    )


def evidence_alt() -> str:
    p = PUBLIC["studies"]["primary"]["phases"]
    s = PUBLIC["studies"]["second"]["phases"]
    vp = VALID["primary"]["phases"]
    vs = VALID["second"]["phases"]
    return (
        "Two stacked forest plots aligning original, validation and prospective paired gains with ±1.96 SE "
        f"whiskers. Study I: original mechanism {signed(PRIMARY['phases']['mechanism']['summary']['delta'])} "
        f"(SE {fmt(PRIMARY['phases']['mechanism']['summary']['se'])}), original stress "
        f"{num0(PRIMARY['phases']['stress']['summary']['delta'])}, validation mechanism "
        f"{signed(vp['mechanism']['gain'][0])} (SE {fmt(vp['mechanism']['gain'][1])}), validation stress "
        f"{num0(vp['stress']['gain'][0])}, prospective mechanism {signed(p['mechanism']['gain'][0])} "
        f"(SE {fmt(p['mechanism']['gain'][1])}), prospective stress {num0(p['stress']['gain'][0])} with "
        f"{p['stress']['ties']} ties, prospective restored {num0(p['restored']['gain'][0])}. "
        f"Study II: original stress {fmt(SECOND['phases']['stress']['summary']['delta'])} "
        f"(SE {fmt(SECOND['phases']['stress']['summary']['se'])}), validation stress "
        f"{fmt(vs['stress']['gain'][0])} (SE {fmt(vs['stress']['gain'][1])}), prospective stress "
        f"{fmt(s['stress']['gain'][0])} (SE {fmt(s['stress']['gain'][1])}), prospective restored "
        f"{fmt(s['restored']['gain'][0])} (SE {fmt(s['restored']['gain'][1])})."
    )


def sensitivity_caption() -> str:
    cell = [c for c in EXPL_P["cells"] if c["gain"][0] != 0][0]
    p30 = [c for c in EXPL_S["cells"] if c["context"] == 0.3]
    p90 = [c for c in EXPL_S["cells"] if c["context"] == 0.9]
    return (
        f"Exploratory single-factor sensitivity on {EXPL_P['n']} shared labels per cell; points are mean paired gains "
        "with ±1.96 paired SE whiskers and lines guide the eye. Left: Study I gain in net deployment utility "
        "per funding decision across audit delay for two assumed audit fees; only the free one-tick cell "
        f"is nonzero ({fmt(cell['gain'][0])}, SE {fmt(cell['gain'][1])}; paired interaction "
        f"{fmt(EXPL_P['interaction'][0])}, SE {fmt(EXPL_P['interaction'][1])}). Right: Study II gain in net "
        "deployment utility per multisite replication across true negative-report disclosure for policy "
        f"assumptions 0.30 and 0.90; the 0.30 curve falls from {fmt(p30[0]['gain'][0])} "
        f"(SE {fmt(p30[0]['gain'][1])}) to {fmt(p30[-1]['gain'][0])} (SE {fmt(p30[-1]['gain'][1])}) while "
        f"the 0.90 curve spans {fmt(p90[0]['gain'][0])} to {fmt(p90[-1]['gain'][0])}; paired interaction "
        f"{fmt(EXPL_S['interaction'][0])} (SE {fmt(EXPL_S['interaction'][1])})."
    )


def sensitivity_alt() -> str:
    cells_p = ", ".join(
        f"delay {c['value']} at fee {c['context']}: gain {fmt(c['gain'][0])} (SE {fmt(c['gain'][1])})"
        for c in EXPL_P["cells"]
    )
    cells_s = "; ".join(
        f"publish {c['value']} assumed {c['context']}: {fmt(c['gain'][0])} (SE {fmt(c['gain'][1])})"
        for c in EXPL_S["cells"]
    )
    return (
        f"Two-panel exploratory sensitivity forest with ±1.96 SE whiskers on {EXPL_P['n']} shared labels per cell. "
        f"Study I audit grid: {cells_p}. Study II registry grid: {cells_s}."
    )


def sample_summary(key: str) -> dict:
    orig = PRIMARY if key == "primary" else SECOND
    val = VALID[key]["phases"]["mechanism"]
    pub = PUBLIC["studies"][key]["phases"]["stress"]
    return {
        "dev": orig["phases"]["development"]["summary"]["n"],
        "mech": orig["phases"]["mechanism"]["summary"]["n"],
        "stress": orig["phases"]["stress"]["summary"]["n"],
        "val": val["n"],
        "pub": pub["n"],
    }


def design_caption() -> str:
    p = DESIGN_P
    s = DESIGN_S
    sp = sample_summary("primary")
    ss = sample_summary("second")
    n_front = EXT["seed_range"][1] - EXT["seed_range"][0] + 1
    g_dev = GEN["phases"]["development"]["n"]
    g_hold = GEN["phases"]["heldout"]["n"]
    return (
        "Schematic and parameter summary of the two linked paired studies and original controls. "
        f"Study I ({p['baseline']} versus {p['proposal']}, {p['unit']}) uses audit delay "
        f"{p['parameters']['audit_delay']} and fee {p['parameters']['audit_price']} in development, "
        f"deadline {p['parameters']['deadline']}, and {sp['dev']} development, {sp['mech']} mechanism, "
        f"{sp['stress']} stress, plus {sp['val']} validation and {sp['pub']} prospective labels. "
        f"Study II ({s['baseline']} versus {s['proposal']}, {s['unit']}) uses {s['parameters']['sites']} "
        f"registered sites with positive disclosure {s['parameters']['publish_positive']} and negative "
        f"disclosure {s['parameters']['publish_negative']} in development, plus equal-rate mechanism and "
        f"selective stress settings on the same sample sizes ({ss['dev']}/{ss['mech']}/{ss['stress']} "
        f"development/mechanism/stress; {ss['val']} validation; {ss['pub']} prospective). Original controls "
        f"use {len(PILOT['pilot']['seeds'])} pilot worlds, {n_front} frontier histories and "
        f"{g_dev}/{g_hold} generative worlds; all components are finite synthetic simulators."
    )


def design_alt() -> str:
    p = DESIGN_P["parameters"]
    s = DESIGN_S["parameters"]
    sp = sample_summary("primary")
    n_front = EXT["seed_range"][1] - EXT["seed_range"][0] + 1
    domain_counts = sorted({r["reports"] for r in json.loads((ROOT / "evidence/domain-check.json").read_text())["measures"]["rows"]})
    acq = json.loads((ROOT / "evidence/acquisition.json").read_text())
    return (
        "Protocol schematic with two study columns and a bottom control strip. Study I: fixed source versus "
        f"priced audit, deadline {p['deadline']}, audit development delay {p['audit_delay']}, audit fee "
        f"{p['audit_price']}, overlap prevalence {p['overlap_prevalence']}, threshold {p['deployment_threshold']}; "
        f"units {DESIGN_P['unit']}. Study II: available site only versus registry likelihood, {s['sites']} sites, "
        f"positive disclosure {s['publish_positive']}, negative disclosure {s['publish_negative']}, threshold "
        f"{s['deployment_threshold']}; units {DESIGN_S['unit']}. Sample sizes {sp['dev']} development, "
        f"{sp['mech']} mechanism, {sp['stress']} stress, {sp['val']} validation, {sp['pub']} prospective labels "
        f"per study; bottom strip lists {len(PILOT['pilot']['seeds'])} pilot worlds, {n_front} frontier "
        f"histories, variance-floor counts {domain_counts} and {acq['plan_count']} sensing schedules."
    )


def cover_alt() -> str:
    p = PUBLIC["studies"]["primary"]["phases"]
    s = PUBLIC["studies"]["second"]["phases"]
    return (
        "Graphical abstract for replication design under cohort overlap and selective disclosure. Two linked "
        f"synthetic studies use {p['stress']['n']} fresh paired worlds per setting. Study I pairs a historical "
        "report with an optional overlap audit before source choice: prospective stress gain "
        f"{num0(p['stress']['gain'][0])} utility units per funding decision (SE {fmt(p['stress']['gain'][1])}; "
        f"{p['stress']['ties']} of {p['stress']['n']} ties) and mechanism gain {signed(p['mechanism']['gain'][0])} "
        f"(SE {fmt(p['mechanism']['gain'][1])}). Study II treats missing registered sites as observations: "
        f"prospective stress gain {fmt(s['stress']['gain'][0])} utility units per multisite replication "
        f"(SE {fmt(s['stress']['gain'][1])}; {s['stress']['wins']} wins, {s['stress']['ties']} ties, "
        f"{s['stress']['losses']} losses), reversing to {fmt(s['restored']['gain'][0])} "
        f"(SE {fmt(s['restored']['gain'][1])}) when negative-report disclosure is restored. "
        "Finite synthetic simulators with paired standard errors; no field validation."
    )


# --------------------------------------------------------------------------- figures


def draw_cover() -> None:
    p = PUBLIC["studies"]["primary"]["phases"]
    s = PUBLIC["studies"]["second"]["phases"]
    fig, ax = canvas((12, 8))
    ax.plot([0.045, 0.955], [0.955, 0.955], color=BLUE, lw=2.6, solid_capstyle="butt")
    ax.text(
        0.045, 0.928,
        f"GNN  /  {EDITION['series'].upper()}  /  {EDITION['id']}",
        color=BLUE, fontsize=11, fontweight="bold", va="center",
    )
    ax.text(
        0.955, 0.928,
        f"PREPRINT {PUBLICATION['version']}  ·  DOI {PUBLICATION['doi']}",
        color=MUTED, fontsize=9.5, ha="right", va="center",
    )
    ax.text(0.045, 0.862, PUBLICATION["heading"], color=INK, fontsize=31, fontweight="bold", va="center")
    ax.text(
        0.045, 0.812,
        "Cohort overlap audits and selective disclosure in paired synthetic funding decisions",
        color=MUTED, fontsize=12.5, va="center",
    )

    cards = [
        (0.045, 0.445, BLUE, PALE_BLUE),
        (0.510, 0.445, TEAL, PALE_TEAL),
    ]
    for x0, width, color, fill in cards:
        ax.add_patch(
            FancyBboxPatch(
                (x0, 0.240), width, 0.530,
                boxstyle="round,pad=0.004,rounding_size=0.014",
                linewidth=1.5, edgecolor=RULE, facecolor=WHITE, zorder=0,
            )
        )
        ax.plot([x0 + 0.022, x0 + width - 0.022], [0.757, 0.757], color=color, lw=1.2)

    # Left card: Study I
    lx = 0.067
    ax.text(lx, 0.725, "I · Priced and delayed overlap audit", color=BLUE, fontsize=14.5, fontweight="bold", va="center")
    ax.text(lx, 0.692, "Is paying for an overlap audit worth it before choosing a source?", color=MUTED, fontsize=10, va="center")
    ybox = 0.630

    def box(x, w, title, sub, color, fill):
        ax.add_patch(
            FancyBboxPatch(
                (x, ybox - 0.033), w, 0.066,
                boxstyle="round,pad=0.003,rounding_size=0.008",
                linewidth=1.2, edgecolor=color, facecolor=fill, zorder=2,
            )
        )
        ax.text(x + w / 2, ybox + 0.006, title, ha="center", va="center", fontsize=8.6, color=INK, fontweight="bold", zorder=3)
        ax.text(x + w / 2, ybox - 0.017, sub, ha="center", va="center", fontsize=7.4, color=MUTED, zorder=3)

    box(0.067, 0.083, "Historical", "report", BLUE, PALE_BLUE)
    box(0.184, 0.094, "Audit", "fee · delay", BLUE, PALE_BLUE)
    box(0.312, 0.150, "Source choice", "stop / reuse / fresh", BLUE, PALE_BLUE)
    for x_start, x_end in ((0.152, 0.180), (0.280, 0.308)):
        ax.add_patch(
            FancyArrowPatch((x_start, ybox), (x_end, ybox), arrowstyle="-|>", mutation_scale=11, color=BLUE, lw=1.4)
        )
    ax.text(lx, 0.578, "Audit must arrive before the deadline to act", color=MUTED, fontsize=8.3, style="italic")

    ax.text(lx, 0.532, num0(p["stress"]["gain"][0]), color=BLUE, fontsize=29, fontweight="bold", va="center")
    ax.text(lx + 0.085, 0.540, "stress paired gain", color=INK, fontsize=9.4, va="center")
    ax.text(lx + 0.085, 0.516, f"SE {fmt(p['stress']['gain'][1], 3)} · {p['stress']['ties']}/{p['stress']['n']} ties",
            color=MUTED, fontsize=8.3, va="center")
    ax_mini = fig.add_axes([0.116, 0.270, 0.326, 0.185])
    rows = ["Mechanism", "Stress", "Restored"]
    vals = [p["mechanism"]["gain"], p["stress"]["gain"], p["restored"]["gain"]]
    for i, (label, (mean, se)) in enumerate(zip(rows, vals)):
        color = BLUE if i == 0 else MUTED
        ax_mini.errorbar(
            mean, i, xerr=1.96 * se, fmt="o" if i == 0 else "s",
            color=color, ecolor=color, capsize=3.5, lw=1.6, ms=6, zorder=3,
        )
        txt = f"{signed(mean)} (SE {fmt(se)})" if i == 0 else f"{num0(mean)} (SE {fmt(se, 3)})"
        label_x = mean + max(0.004, 1.96 * abs(se) + 0.003)
        ax_mini.text(label_x, i, txt,
                     ha="left", va="center", fontsize=7.4, color=color,
                     bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.4, alpha=0.9))
    ax_mini.axvline(0, color=MUTED, lw=1)
    ax_mini.set_xlim(-0.042, 0.060)
    ax_mini.set_ylim(2.55, -0.55)
    ax_mini.set_yticks(range(3), rows, fontsize=8.2)
    ax_mini.tick_params(axis="x", labelsize=7.4, pad=2, length=0)
    ax_mini.set_xlabel("paired gain (utility units)", fontsize=7.6, labelpad=2)
    ax_mini.set_title(f"Prospective paired gain ({p['stress']['n']} labels) · whiskers: ±1.96 paired SE", fontsize=8.2, loc="left", color=INK, pad=4)
    for spine in ax_mini.spines.values():
        spine.set_visible(False)
    ax_mini.grid(axis="x", color="#e4ebef", lw=0.7)
    ax_mini.set_axisbelow(True)

    # Right card: Study II
    rx = 0.532
    ax.text(rx, 0.725, "II · Registry-aware multisite replication", color=TEAL, fontsize=14.5, fontweight="bold", va="center")
    ax.text(rx, 0.692, "Does counting missing registered sites improve deployment?", color=MUTED, fontsize=10, va="center")
    for row in range(2):
        for col in range(7):
            xi = rx + col * 0.019
            yi = 0.645 - row * 0.030
            missing = (row, col) in {(0, 1), (0, 5), (1, 3)}
            if missing:
                ax.add_patch(Circle((xi, yi), 0.0062, facecolor=WHITE, edgecolor=TEAL, lw=1.2, linestyle="--", zorder=2))
                ax.text(xi, yi, "?", ha="center", va="center", fontsize=6.0, color=TEAL, zorder=3)
            else:
                ax.add_patch(Circle((xi, yi), 0.0062, facecolor=TEAL, edgecolor=TEAL, lw=1.0, zorder=2))
    ax.text(rx, 0.586, f"{DESIGN_S['parameters']['sites']} sites · dashed open = missing",
            color=MUTED, fontsize=7.8, style="italic")
    ax.add_patch(
        FancyArrowPatch((rx + 0.143, 0.625), (rx + 0.178, 0.625), arrowstyle="-|>", mutation_scale=11, color=TEAL, lw=1.4)
    )
    ax.add_patch(
        FancyBboxPatch(
            (rx + 0.182, 0.595), 0.115, 0.060,
            boxstyle="round,pad=0.003,rounding_size=0.008",
            linewidth=1.2, edgecolor=TEAL, facecolor=PALE_TEAL, zorder=2,
        )
    )
    ax.text(rx + 0.240, 0.633, "Missing-site", ha="center", va="center", fontsize=8.4, color=INK, fontweight="bold", zorder=3)
    ax.text(rx + 0.240, 0.612, "likelihood", ha="center", va="center", fontsize=8.4, color=INK, fontweight="bold", zorder=3)

    ax.text(rx, 0.532, signed(s["stress"]["gain"][0]), color=TEAL, fontsize=29, fontweight="bold", va="center")
    ax.text(rx + 0.175, 0.540, "stress paired gain", color=INK, fontsize=9.4, va="center")
    ax.text(rx + 0.175, 0.516, f"SE {fmt(s['stress']['gain'][1])} · {s['stress']['n']} pairs",
            color=MUTED, fontsize=8.3, va="center")
    ax.text(rx, 0.478, f"{s['stress']['wins']} wins · {s['stress']['ties']} ties · {s['stress']['losses']} losses · "
            f"restored {fmt(s['restored']['gain'][0])} (SE {fmt(s['restored']['gain'][1])})",
            color=INK, fontsize=7.9, va="center")
    ax_mini2 = fig.add_axes([0.580, 0.270, 0.324, 0.168])
    rows2 = ["Mechanism", "Stress", "Restored"]
    vals2 = [s["mechanism"]["gain"], s["stress"]["gain"], s["restored"]["gain"]]
    for i, (label, (mean, se)) in enumerate(zip(rows2, vals2)):
        color = TEAL if i == 1 else MUTED
        ax_mini2.errorbar(
            mean, i, xerr=1.96 * se, fmt="D" if i == 1 else "s",
            color=color, ecolor=color, capsize=3.5, lw=1.6, ms=6, zorder=3,
        )
        if i == 1:
            txt = f"+{fmt(mean)} (SE {fmt(se)})"
        elif i == 2:
            txt = f"{fmt(mean)} (SE {fmt(se)})"
        else:
            txt = f"{num0(mean)} (SE {fmt(se, 3)})"
        label_x = mean + max(0.025, 1.96 * abs(se) + 0.018)
        ax_mini2.text(label_x, i, txt, ha="left", va="center", fontsize=7.2, color=color,
                      bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.4, alpha=0.9))
    ax_mini2.axvline(0, color=MUTED, lw=1)
    ax_mini2.set_xlim(-0.10, 0.78)
    ax_mini2.set_ylim(2.55, -0.55)
    ax_mini2.set_yticks(range(3), rows2, fontsize=8.2)
    ax_mini2.tick_params(axis="x", labelsize=7.4, pad=2, length=0)
    ax_mini2.set_xlabel("paired gain (utility units)", fontsize=7.6, labelpad=2)
    ax_mini2.set_title(f"Prospective paired gain ({s['stress']['n']} labels) · whiskers: ±1.96 paired SE", fontsize=8.2, loc="left", color=INK, pad=4)
    for spine in ax_mini2.spines.values():
        spine.set_visible(False)
    ax_mini2.grid(axis="x", color="#e4ebef", lw=0.7)
    ax_mini2.set_axisbelow(True)

    # Bottom takeaway and scope
    takeaway = textwrap.fill(
        "Additional evidence pays when it can change a feasible decision in time — and when missing-evidence models stay calibrated.",
        86,
    )
    for i, line in enumerate(takeaway.splitlines()):
        ax.text(0.045, 0.198 - i * 0.030, line, color=INK, fontsize=13.0, fontweight="bold", va="center")
    ax.text(
        0.045, 0.128,
        f"Two synthetic paired studies · {p['stress']['n']} fresh paired labels per setting in prospective replication and independent validation · "
        f"{len(PILOT['pilot']['seeds'])}-world Gaussian pilot controls · paired standard errors",
        color=MUTED, fontsize=8.8, va="center",
    )
    ax.text(
        0.045, 0.086,
        "Finite simulators with stipulated fees, thresholds and disclosure rates; ±1.96 paired SE intervals; no field validation. "
        f"Source: evidence/public-summary.json and evidence/pilot.json · DOI {PUBLICATION['doi']}",
        color=MUTED, fontsize=7.6, va="center",
    )
    save(fig, "cover.png")

def draw_design() -> None:
    p = DESIGN_P
    s = DESIGN_S
    fig, ax = canvas((12, 7.6))
    header(ax, "METHODS  /  PROTOCOL SCHEMATIC", "Two paired studies, one decision boundary",
           "Policy sees public history; evaluator scores latent world")
    # flow strip
    flow = [("Latent world", "θ, overlap, disclosures"), ("Public history", "reports, charges, registry"),
            ("Policy action", "feasible purchase or stop"), ("Evaluator", "terminal score and recovery")]
    fy = 0.735
    x = 0.055
    for i, (a, b) in enumerate(flow):
        w = 0.205
        ax.add_patch(FancyBboxPatch((x, fy - 0.038), w, 0.076,
                                    boxstyle="round,pad=0.004,rounding_size=0.010",
                                    linewidth=1.2, edgecolor=BLUE, facecolor=PALE_BLUE))
        ax.text(x + w / 2, fy + 0.010, a, ha="center", va="center", fontsize=9.6, fontweight="bold", color=INK)
        ax.text(x + w / 2, fy - 0.017, b, ha="center", va="center", fontsize=7.8, color=MUTED)
        if i < 3:
            ax.add_patch(FancyArrowPatch((x + w + 0.006, fy), (x + w + 0.026, fy),
                                         arrowstyle="-|>", mutation_scale=10, color=MUTED, lw=1.3))
        x += w + 0.032

    # Study columns
    n_p_dev = PRIMARY["phases"]["development"]["summary"]["n"]
    n_p_mech = PRIMARY["phases"]["mechanism"]["summary"]["n"]
    n_p_stress = PRIMARY["phases"]["stress"]["summary"]["n"]
    n_vp = VALID["primary"]["phases"]["mechanism"]["n"]
    n_pp = PUBLIC["studies"]["primary"]["phases"]["stress"]["n"]
    n_s_dev = SECOND["phases"]["development"]["summary"]["n"]
    n_s_mech = SECOND["phases"]["mechanism"]["summary"]["n"]
    n_s_stress = SECOND["phases"]["stress"]["summary"]["n"]
    n_vs = VALID["second"]["phases"]["stress"]["n"]
    n_ps = PUBLIC["studies"]["second"]["phases"]["stress"]["n"]

    def column(x0, color, fill, title, question, rows):
        ax.add_patch(FancyBboxPatch((x0, 0.175), 0.44, 0.505,
                                    boxstyle="round,pad=0.004,rounding_size=0.012",
                                    linewidth=1.4, edgecolor=color, facecolor=WHITE))
        ax.plot([x0 + 0.022, x0 + 0.418], [0.645, 0.645], color=color, lw=1.2)
        ax.text(x0 + 0.022, 0.622, title, color=color, fontsize=13.2, fontweight="bold", va="center")
        wrapped = textwrap.fill(question, 62)
        ax.text(x0 + 0.022, 0.595, wrapped, color=MUTED, fontsize=8.4, va="top")
        y = 0.520
        for label, value in rows:
            ax.text(x0 + 0.022, y, label, color=MUTED, fontsize=7.9, va="top")
            wrapped_v = textwrap.fill(value, 50)
            lines = wrapped_v.splitlines()
            for j, line in enumerate(lines):
                ax.text(x0 + 0.125, y - j * 0.021, line, color=INK, fontsize=7.3, va="top", fontweight="bold" if j == 0 else "normal")
            y -= max(2, len(lines)) * 0.022 + 0.007

    column(
        0.045, BLUE, PALE_BLUE, "I · Priced and delayed overlap audit", p["question"],
        [
            ("Arms", f"{p['baseline']} vs {p['proposal']}; unit: {p['unit']}"),
            ("Model", f"historical_signal {p['parameters']['historical_signal']}, reuse_signal {p['parameters']['reuse_signal']}, fresh_signal {p['parameters']['fresh_signal']}, shock {p['parameters']['shock']}"),
            ("Settings", f"deadline {p['parameters']['deadline']}; development audit delay {p['parameters']['audit_delay']}, fee {p['parameters']['audit_price']}, overlap {p['parameters']['overlap_prevalence']}; stress delay {p['settings']['stress']['audit_delay']}, fee {p['settings']['stress']['audit_price']}, overlap {p['settings']['stress']['overlap_prevalence']}"),
            ("Samples", f"development {n_p_dev}, mechanism {n_p_mech}, stress {n_p_stress}; validation {n_vp}; prospective {n_pp} paired worlds/labels"),
            ("Outcome", "primary net deployment utility per funding decision; recovery " + p["recovery"]),
        ],
    )
    column(
        0.515, TEAL, PALE_TEAL, "II · Registry-aware multisite replication", s["question"],
        [
            ("Arms", f"{s['baseline']} vs {s['proposal']}; unit: {s['unit']}"),
            ("Model", f"sites {s['parameters']['sites']} (7 per track), signal {s['parameters']['signal']}, heterogeneity {s['parameters']['heterogeneity']}, publish positive {s['parameters']['publish_positive']}, publish negative {s['parameters']['publish_negative']}"),
            ("Settings", f"mechanism equal rates at {s['settings']['mechanism']['publish_negative']} with gap {s['settings']['mechanism']['negative_report_gap']}; stress negative {s['settings']['stress']['publish_negative']}, heterogeneity {s['settings']['stress']['heterogeneity']}; threshold {s['parameters']['deployment_threshold']}"),
            ("Samples", f"development {n_s_dev}, mechanism {n_s_mech}, stress {n_s_stress}; validation {n_vs}; prospective {n_ps} paired worlds/labels"),
            ("Outcome", "primary net deployment utility per multisite replication; recovery " + s["recovery"]),
        ],
    )

    # Bottom strip: original controls and checks
    ax.add_patch(FancyBboxPatch((0.045, 0.030), 0.91, 0.115,
                                boxstyle="round,pad=0.004,rounding_size=0.010",
                                linewidth=1.1, edgecolor=RULE, facecolor=WHITE))
    ax.text(0.062, 0.123, "ORIGINAL CONTROLS AND CHECKS", color=BLUE, fontsize=8.1, fontweight="bold", va="center")
    pilot_worlds = len(PILOT["pilot"]["seeds"])
    pilot_claims = len(PILOT["design"]["claims"])
    pilot_budget = PILOT["design"]["budget"]
    pilot_subsets = PILOT["design"]["initial_affordable_subsets"]
    n_front = EXT["seed_range"][1] - EXT["seed_range"][0] + 1
    n_g_dev = GEN["phases"]["development"]["n"]
    n_g_hold = GEN["phases"]["heldout"]["n"]
    domain_counts = sorted({r["reports"] for r in json.loads((ROOT / "evidence/domain-check.json").read_text())["measures"]["rows"]})
    acq = json.loads((ROOT / "evidence/acquisition.json").read_text())
    checks = [
        f"Gaussian pilot: {pilot_worlds} worlds × {pilot_claims} claims, budget {pilot_budget}, {pilot_subsets} feasible subsets",
        f"Sharing sweep: {pilot_worlds} histories × 5 weights; frontier: {n_front} histories × ceilings 0–6",
        f"Cohort floor: n in {{{','.join(str(x) for x in domain_counts)}}}, 3 variance pairs, exact checks",
        f"Delivery study: {n_g_dev} development + {n_g_hold} held-out worlds; sensing: {acq['plan_count']} schedules",
    ]
    x = 0.062
    for i, line in enumerate(checks):
        ax.text(x, 0.078, "•", color=BLUE, fontsize=8.5, va="center")
        ax.text(x + 0.012, 0.078, textwrap.fill(line, 38), color=INK, fontsize=7.5, va="center")
        x += 0.228
    save(fig, "design-schematic.png")


def draw_plate1() -> None:
    labels = panel_spec(1)["labels"]
    values = [PILOT["alpha_variance"][label] for label in labels]
    fig, ax = canvas((10, 7))
    header(ax, "EVIDENCE PLATE 01 / 04", panel_spec(1)["title"],
           "Known overlap · alpha target-effect posterior variance (squared effect units) · lower is better")
    design = PILOT["design"]
    ax.text(
        0.955, 0.798,
        f"{len(design['claims'])} claims · {len(design['labs'])} labs · {len(design['cohorts'])} cohorts · "
        f"budget {design['budget']} · {design['historical_studies']} historical studies · "
        f"{design['initial_affordable_subsets']} feasible subsets",
        color=MUTED, fontsize=8.6, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.215, 0.315, 0.70, 0.42])
    baseline = values[0]
    colors = [MUTED, BLUE, TEAL, ORANGE]
    markers = ["o", "s", "D", "^"]
    ax_plot.axvline(baseline, color=MUTED, ls="--", lw=1.2)
    ax_plot.text(baseline, -0.92, f"History only baseline {fmt(baseline)}", color=MUTED, fontsize=8.3, ha="center", va="bottom")
    for i, (label, value, color, marker) in enumerate(zip(labels, values, colors, markers)):
        y = i
        ax_plot.plot([0.10, value], [y, y], color=RULE, lw=2.4, zorder=1)
        ax_plot.scatter([value], [y], s=95, marker=marker, color=color, edgecolor=WHITE, linewidth=1.0, zorder=3)
        label_text = fmt(value) if i == 0 else f"{fmt(value)}  (Δ {signed(value - baseline)})"
        ax_plot.text(value + 0.008, y, label_text, color=color, fontsize=10.2, fontweight="bold", va="center", ha="left")
    ax_plot.set_yticks(range(len(labels)), labels, fontsize=10)
    ax_plot.set_ylim(len(labels) - 0.45, -0.55)
    ax_plot.set_xlim(0.10, 0.43)
    ax_plot.set_xlabel("posterior variance (squared effect units)", fontsize=9.5, labelpad=4)
    ax_plot.tick_params(axis="both", length=0, pad=4)
    ax_plot.grid(axis="x", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    footer(ax, EDITION["interpretation"][0] + " Values are conditional on the fixture observation design.")
    save(fig, "panel-1.png")


def draw_plate2() -> None:
    fig, ax = canvas((10, 7))
    header(ax, "EVIDENCE PLATE 02 / 04", panel_spec(2)["title"],
           "Predictive log loss on matched worlds (nats per claim) · lower is better")
    n_worlds = len(PILOT["pilot"]["seeds"])
    n_claims = len(PILOT["design"]["claims"])
    ax.text(
        0.955, 0.798,
        f"{n_worlds} matched worlds × {n_claims} claims = {n_worlds * n_claims} claim-world scores",
        color=MUTED, fontsize=8.8, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.145, 0.315, 0.69, 0.42])
    policies = ["independent", "fixed", "adaptive"]
    names = ["Independent\npooling", "Covariance-aware\nfixed", "Covariance-aware\nadaptive"]
    colors = [MUTED, BLUE, TEAL]
    markers = ["o", "s", "D"]
    worlds = PILOT["pilot"]["worlds"]
    for seed_index in range(n_worlds):
        series = [worlds[k][seed_index]["mean_negative_log_density"] for k in policies]
        ax_plot.plot(range(3), series, color=RULE, lw=1.0, alpha=0.9, zorder=1)
    means = [PILOT["pilot"]["means"][k]["mean_negative_log_density"] for k in policies]
    for i, (name, color, marker) in enumerate(zip(names, colors, markers)):
        ax_plot.scatter([i], [means[i]], s=130, marker=marker, color=color, edgecolor=WHITE, linewidth=1.0, zorder=4)
        ax_plot.text(i + 0.09, means[i], fmt(means[i]), color=color, fontsize=10.5, fontweight="bold", va="center")
    ax_plot.set_xticks(range(3), names, fontsize=9.3)
    ax_plot.set_xlim(-0.35, 2.65)
    lo = min(worlds[k][j]["mean_negative_log_density"] for k in policies for j in range(n_worlds))
    hi = max(worlds[k][j]["mean_negative_log_density"] for k in policies for j in range(n_worlds))
    pad = 0.12
    ax_plot.set_ylim(lo - pad, hi + pad)
    ax_plot.set_ylabel("log loss (nats per claim)", fontsize=9.5)
    ax_plot.tick_params(length=0, pad=4)
    ax_plot.grid(axis="y", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    fixed_minus = PILOT["pilot"]["fixed_minus_independent"]["mean_negative_log_density"]
    adapt_minus = PILOT["pilot"]["adaptive_minus_fixed"]["mean_negative_log_density"]
    note = (
        f"Paired differences (nats per claim): fixed − independent {fmt(fixed_minus['mean'])} "
        f"(SE {fmt(fixed_minus['world_se'])}); adaptive − fixed +{fmt(adapt_minus['mean'])} "
        f"(SE {fmt(adapt_minus['world_se'])}). Grey lines join the same world; markers show the policy means."
    )
    ax.text(0.045, 0.245, textwrap.fill(note, 108), color=INK, fontsize=8.6, va="top")
    footer(ax, EDITION["interpretation"][1])
    save(fig, "panel-2.png")


def draw_plate3() -> None:
    fig, ax = canvas((10, 7))
    header(ax, "EVIDENCE PLATE 03 / 04", panel_spec(3)["title"],
           "Marginal 90% interval coverage within matched worlds · nominal 0.90")
    n_worlds = len(PILOT["pilot"]["seeds"])
    n_claims = len(PILOT["design"]["claims"])
    ax.text(
        0.955, 0.798,
        f"{n_worlds} worlds × {n_claims} claims = {n_worlds * n_claims} intervals per policy; each dot is one world",
        color=MUTED, fontsize=8.6, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.235, 0.315, 0.62, 0.42])
    policies = ["independent", "fixed", "adaptive"]
    labels = ["Independent pooling", "Covariance-aware fixed", "Covariance-aware adaptive"]
    colors = [MUTED, BLUE, TEAL]
    markers = ["o", "s", "D"]
    worlds = PILOT["pilot"]["worlds"]
    ax_plot.axvline(0.90, color=ORANGE, ls="--", lw=1.2)
    ax_plot.text(0.90, -0.82, "nominal 0.90", color=ORANGE, fontsize=8.2, ha="center", va="bottom")
    for row, (key, color, marker) in enumerate(zip(policies, colors, markers)):
        vals = [w["coverage90"] for w in worlds[key]]
        counts: dict[float, int] = {}
        for v in vals:
            counts[round(float(v), 6)] = counts.get(round(float(v), 6), 0) + 1
        for v in sorted(counts):
            count = counts[v]
            for k in range(count):
                offset = (k - (count - 1) / 2) * 0.125
                ax_plot.scatter([v], [row + offset], s=34, marker=marker, color=color, alpha=0.8, edgecolors="none", zorder=3)
            if count > 1:
                bottom = row + (count - 1) / 2 * 0.125
                ax_plot.text(v, bottom + 0.075, f"n={count}", ha="center", va="top", fontsize=7.4, color=color, fontweight="bold")
        mean = PILOT["pilot"]["means"][key]["coverage90"]
        ax_plot.plot([mean, mean], [row - 0.28, row + 0.28], color=INK, lw=1.6, zorder=4)
        ax_plot.scatter([mean], [row], s=120, marker="D", color=WHITE, edgecolor=INK, linewidth=1.4, zorder=5)
        ax_plot.text(1.035, row, f"mean {fmt(mean, 3)}", color=INK, fontsize=9.5, fontweight="bold", va="center")
    ax_plot.set_yticks(range(3), labels, fontsize=9.5)
    ax_plot.set_ylim(2.65, -0.65)
    ax_plot.set_xlim(-0.03, 1.03)
    ax_plot.set_xticks([0, 1 / 3, 2 / 3, 1], ["0", "1/3", "2/3", "1"])
    ax_plot.set_xlabel("fraction of claims covered", fontsize=9.5, labelpad=4)
    ax_plot.tick_params(length=0, pad=4)
    ax_plot.grid(axis="x", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    footer(ax, EDITION["interpretation"][2])
    save(fig, "panel-3.png")


def draw_plate4() -> None:
    fig, ax = canvas((10, 7))
    header(ax, "EVIDENCE PLATE 04 / 04", panel_spec(4)["title"],
           "Equal-spend alpha designs: three reanalyses vs one fresh sample · lower is better")
    worlds = PILOT["equal_spend"]["worlds"]
    left = {w["seed"]: w for w in worlds["One fresh sample"]}
    right = {w["seed"]: w for w in worlds["Three reanalyses"]}
    seeds = sorted(left)
    diffs = [left[s]["mean_negative_log_density"] - right[s]["mean_negative_log_density"] for s in seeds]
    design = PILOT["equal_spend"]["designs"]
    n_claims = len(PILOT["design"]["claims"])
    ax.text(
        0.955, 0.798,
        f"{len(seeds)} matched worlds × {n_claims} claims; both spend {PILOT['equal_spend']['means']['One fresh sample']['spent']} of {PILOT['design']['budget']} budget units; nats per claim",
        color=MUTED, fontsize=8.2, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.145, 0.315, 0.69, 0.42])
    ymax = max(abs(d) for d in diffs)
    for i, d in enumerate(diffs):
        color = TEAL if d < 0 else ORANGE
        ax_plot.barh(i, d, color=color, height=0.62, edgecolor=color)
        ax_plot.text(d + (-0.004 if d < 0 else 0.004), i, signed(d, 3),
                     ha="right" if d < 0 else "left", va="center", fontsize=7.8, color=INK,
                     bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.6))
    mean_diff = PILOT["equal_spend"]["fresh_minus_reanalysis"]["mean_negative_log_density"]
    ax_plot.axvline(0, color=INK, lw=1.0)
    ax_plot.axvline(mean_diff["mean"], color=BLUE, ls="--", lw=1.3)
    ax_plot.set_yticks(range(len(seeds)), [f"seed {s}" for s in seeds], fontsize=8.6)
    ax_plot.set_ylim(len(seeds) - 0.35, -0.65)
    ax_plot.set_xlim(-ymax * 1.45, ymax * 1.45)
    ax_plot.set_xlabel("fresh minus three reanalyses (nats per claim); negative favors fresh", fontsize=8.8, labelpad=4)
    ax_plot.tick_params(length=0, pad=4)
    ax_plot.grid(axis="x", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    means = PILOT["equal_spend"]["means"]
    fav_fresh = sum(d < 0 for d in diffs)
    note = (
        f"Three reanalyses mean {fmt(means['Three reanalyses']['mean_negative_log_density'])}; one fresh sample mean "
        f"{fmt(means['One fresh sample']['mean_negative_log_density'])} nats per claim; dashed line marks paired mean. "
        f"Paired fresh-minus-reanalysis mean {fmt(mean_diff['mean'])} (SE {fmt(mean_diff['world_se'])}); fresh lower in {fav_fresh} of {len(seeds)} worlds."
    )
    ax.text(0.045, 0.245, textwrap.fill(note, 108), color=INK, fontsize=8.5, va="top")
    footer(ax, EDITION["interpretation"][3])
    save(fig, "panel-4.png")


def draw_panel5() -> None:
    contrasts = ROBUST["contrasts"]
    order = [
        ("Fixed − independent", "Fixed - independent"),
        ("Adaptive − fixed", "Adaptive - fixed"),
        ("Fresh − reanalysis", "Fresh - reanalysis"),
    ]
    n_worlds = len(PILOT["pilot"]["seeds"])
    fig, ax = canvas((10, 5.8))
    header(ax, "FOLLOW-UP  /  INFLUENCE", ROBUST["panel"]["title"],
           f"Minimum omitted paired worlds to erase a log-loss lead · fewer means more influential")
    ax.text(
        0.955, 0.798,
        f"{n_worlds} matched worlds per contrast · pilot spend {contrasts['Fixed - independent']['spend_per_world']} units; "
        f"equal-spend contrast {contrasts['Fresh - reanalysis']['spend_per_world']} units",
        color=MUTED, fontsize=7.8, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.19, 0.35, 0.74, 0.36])
    colors = [BLUE, TEAL, ORANGE]
    markers = ["o", "s", "D"]
    for row, (label, key) in enumerate(order):
        c = contrasts[key]
        count = c["minimum_omissions_to_erase"]
        ax_plot.plot([0, count], [row, row], color=RULE, lw=3.0, solid_capstyle="round", zorder=1)
        ax_plot.scatter([count], [row], s=150, marker=markers[row], color=colors[row], edgecolor=WHITE, linewidth=1.0, zorder=3)
        ax_plot.text(count + 0.18, row, f"{count} of {n_worlds}", color=colors[row], fontsize=11, fontweight="bold", va="center")
        loo = c["leave_one_out"]
        lo = min(x["mean_difference"] for x in loo)
        hi = max(x["mean_difference"] for x in loo)
        ax_plot.text(
            4.5, row,
            f"leave-one-out {fmt(lo, 3)} to {fmt(hi, 3)} nats/claim · "
            f"{c['worlds_favoring_left']} left, {c['worlds_favoring_right']} right, {c['tied_worlds']} tied",
            color=MUTED, fontsize=7.4, va="center",
        )
    ax_plot.set_yticks(range(3), [x[0] for x in order], fontsize=9.5)
    ax_plot.set_ylim(2.7, -0.7)
    ax_plot.set_xlim(0, n_worlds + 0.8)
    ax_plot.set_xticks(range(0, n_worlds + 1, 2))
    ax_plot.set_xlabel(f"minimum omitted paired worlds (of {n_worlds})", fontsize=9.3, labelpad=4)
    ax_plot.tick_params(axis="both", length=0, pad=4)
    ax_plot.grid(axis="x", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    footer(
        ax,
        f"Minimum deletions are {contrasts['Fixed - independent']['minimum_omissions_to_erase']}, "
        f"{contrasts['Adaptive - fixed']['minimum_omissions_to_erase']} and "
        f"{contrasts['Fresh - reanalysis']['minimum_omissions_to_erase']}; no single world omission reverses any contrast.",
    )
    save(fig, "panel-5.png")
def draw_panel6() -> None:
    budgets = EXT["budgets"]
    x = [b["budget"] for b in budgets]
    inc = [b["increment"]["mean"] for b in budgets]
    inc_se = [b["increment"]["se"] for b in budgets]
    zero = [b["model_losses"]["0"]["mean"] for b in budgets]
    zero_se = [b["model_losses"]["0"]["se"] for b in budgets]
    half = [b["model_losses"]["0.5"]["mean"] for b in budgets]
    half_se = [b["model_losses"]["0.5"]["se"] for b in budgets]
    fig, ax = canvas((10, 6.4))
    n_hist = EXT["seed_range"][1] - EXT["seed_range"][0] + 1
    header(ax, "CONTRAST  /  BUDGET FRONTIER", EXT["plot"]["title"],
           f"Mean reference value increment and allocation regret across {n_hist} matched histories")
    ax.text(
        0.955, 0.798,
        f"Seeds {EXT['seed_range'][0]}–{EXT['seed_range'][1]} · effect units summed across claims · whiskers: ±1.96 SE",
        color=MUTED, fontsize=8.3, ha="right", va="center",
    )
    top = fig.add_axes([0.11, 0.545, 0.82, 0.215])
    top.bar(x, inc, color=BLUE, width=0.56, edgecolor=BLUE)
    top.errorbar(x, inc, yerr=[1.96 * s for s in inc_se], fmt="none", ecolor=INK, capsize=3, lw=1.0)
    for xi, yi, se in zip(x, inc, inc_se):
        if yi > 0:
            top.text(xi, yi + 1.96 * se + 0.003, fmt(yi), ha="center", va="bottom", fontsize=7.8, color=INK)
    top.set_xticks(x)
    top.set_xticklabels([])
    top.set_ylim(0, 0.074)
    top.set_ylabel("increment", fontsize=9)
    top.tick_params(axis="both", length=0, pad=3)
    top.grid(axis="y", color="#e4ebef", lw=0.8)
    top.set_axisbelow(True)
    for spine in top.spines.values():
        spine.set_visible(False)
    top.set_title("Reference value gain from previous ceiling (mean ±1.96 SE)", fontsize=9, loc="left", color=INK, pad=4)

    bottom = fig.add_axes([0.11, 0.265, 0.82, 0.225])
    bottom.axhline(0, color=MUTED, lw=0.9)
    bottom.errorbar(x, zero, yerr=[1.96 * s for s in zero_se], fmt="-o", color=BLUE, ecolor=BLUE,
                    capsize=3.5, lw=1.8, ms=6, label="Zero sharing assumed")
    bottom.errorbar(x, half, yerr=[1.96 * s for s in half_se], fmt="--s", color=TEAL, ecolor=TEAL,
                    capsize=3.5, lw=1.8, ms=6, label="Half sharing assumed")
    top_y = 0.0155
    bottom.set_ylim(0, top_y)
    for xi, yi, se in zip(x, zero, zero_se):
        if yi > 0:
            bottom.text(xi, min(top_y - 0.0005, yi + 1.96 * se + 0.0006), fmt(yi),
                        fontsize=7.4, color=BLUE, va="bottom", ha="center")
    bottom.set_xticks(x, [str(v) for v in x])
    bottom.set_xlabel("budget ceiling (units)", fontsize=9, labelpad=4)
    bottom.set_ylabel("regret", fontsize=9)
    bottom.tick_params(axis="both", length=0, pad=3)
    bottom.grid(axis="y", color="#e4ebef", lw=0.8)
    bottom.set_axisbelow(True)
    for spine in bottom.spines.values():
        spine.set_visible(False)
    bottom.set_title("Allocation regret by assumed sharing fraction (mean ±1.96 SE)", fontsize=9, loc="left", color=INK, pad=4)
    bottom.legend(frameon=False, fontsize=7.8, loc="upper right", ncol=2)
    footer(
        ax,
        f"Regret peaks at ceiling {budgets[3]['budget']} ({fmt(budgets[3]['model_losses']['0']['mean'])}, "
        f"SE {fmt(budgets[3]['model_losses']['0']['se'])}); largest increment at ceiling {budgets[4]['budget']} "
        f"({fmt(budgets[4]['increment']['mean'])}, SE {fmt(budgets[4]['increment']['se'])}). "
        f"Most plans change at ceiling {budgets[-1]['budget']} ({budgets[-1]['zero_sharing_changed']}).",
    )
    save(fig, "panel-6.png")
def draw_panel7() -> None:
    h = GEN["phases"]["heldout"]
    scores = h["scores"]
    order = [("fixed", "Best fixed", BLUE, "o"), ("adaptive", "Contingent", TEAL, "D"),
             ("independent", "Independent", MUTED, "s"), ("replan", "Replanning", ORANGE, "^")]
    n = h["n"]
    fig, ax = canvas((10, 5.8))
    header(ax, "HELD OUT  /  DELIVERY DISRUPTION", "Held-out net deployment utility",
           "Mean net deployment utility per world under disrupted delivery · higher is better")
    ax.text(
        0.955, 0.798,
        f"{n} held-out worlds (seeds {MEASUREMENTS['allocated_seed_endpoints'][2]}–{MEASUREMENTS['allocated_seed_endpoints'][3]}) · "
        "first two rows form the paired contrast",
        color=MUTED, fontsize=8.2, ha="right", va="center",
    )
    ax_plot = fig.add_axes([0.235, 0.34, 0.62, 0.39])
    for row, (key, label, color, marker) in enumerate(order):
        item = scores[key]
        ax_plot.errorbar(item["mean"], row, xerr=1.96 * item["se"], fmt=marker, color=color,
                         ecolor=color, capsize=4, lw=1.8, ms=7, zorder=3)
        ax_plot.text(0.475, row, f"{fmt(item['mean'])} (SE {fmt(item['se'])})",
                     color=INK, fontsize=8.8, va="center", ha="left")
    ax_plot.set_yticks(range(4), [o[1] for o in order], fontsize=9.6)
    ax_plot.set_ylim(3.55, -0.55)
    ax_plot.set_xlim(0.28, 0.62)
    ax_plot.set_xlabel("mean net deployment utility per world", fontsize=9.3, labelpad=4)
    ax_plot.tick_params(axis="both", length=0, pad=4)
    ax_plot.grid(axis="x", color="#e4ebef", lw=0.8)
    ax_plot.set_axisbelow(True)
    for spine in ax_plot.spines.values():
        spine.set_visible(False)
    c = h["contrast"]
    note = (
        f"Paired contingent − fixed contrast +{fmt(c['mean'])} (SE {fmt(c['se'])}); "
        f"{c['favorable']} worlds favor contingent, {c['ties']} tie, {c['adverse']} favor fixed. "
        f"Mean Brier recovery: fixed {fmt(h['recovery']['fixed']['mean'], 5)}, contingent {fmt(h['recovery']['adaptive']['mean'], 5)}."
    )
    ax.text(0.045, 0.265, textwrap.fill(note, 108), color=INK, fontsize=8.6, va="top")
    footer(ax, "The paired held-out contrast is small relative to its standard error; deployment utility and Brier recovery are distinct endpoints.")
    save(fig, "panel-7.png")
def draw_paired() -> None:
    fig, ax = canvas((10, 8.0))
    header(ax, "PAIRED ESTIMATES  /  TWO EVIDENCE LAYERS", "Original and independent validation contrasts",
           "Mean paired differences; positive values favor the proposed policy; panels use separate scales")
    studies = [
        ("A   Study I · Priced and delayed overlap audit", "primary", PRIMARY, VALID["primary"], "net deployment utility per funding decision"),
        ("B   Study II · Registry-aware multisite replication", "second", SECOND, VALID["second"], "net deployment utility per multisite replication"),
    ]
    top_axes = [fig.add_axes([0.235, 0.535, 0.56, 0.265]), fig.add_axes([0.235, 0.170, 0.56, 0.265])]
    for idx, (title, key, orig, val, unit) in enumerate(studies):
        ax_plot = top_axes[idx]
        rows = [
            ("Mechanism · original", orig["phases"]["mechanism"]["summary"],
             "delta", "se", orig["phases"]["mechanism"]["summary"]["n"], "s", MUTED),
            ("Mechanism · validation", val["phases"]["mechanism"],
             "gain", "se", val["phases"]["mechanism"]["n"], "o", TEAL),
            ("Stress · original", orig["phases"]["stress"]["summary"],
             "delta", "se", orig["phases"]["stress"]["summary"]["n"], "s", MUTED),
            ("Stress · validation", val["phases"]["stress"],
             "gain", "se", val["phases"]["stress"]["n"], "o", TEAL),
        ]
        values = []
        for j, (label, block, mk, sk, n, _, _) in enumerate(rows):
            if mk == "gain":
                mean, se = block[mk]
            else:
                mean, se = block[mk], block[sk]
            values.append((mean, se))
            ax_plot.errorbar(mean, j, xerr=1.96 * se, fmt=rows[j][5], color=rows[j][6],
                             ecolor=rows[j][6], capsize=3.5, lw=1.7, ms=6.5, zorder=3)
            ax_plot.text(mean, j - 0.27, signed(mean, 3),
                         color=INK, fontsize=7.6, ha="center", va="bottom",
                         bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.4, alpha=0.9))
        ax_plot.axvline(0, color=MUTED, lw=1.0)
        bound = max(abs(v) + 2 * s for v, s in values) or 1
        ax_plot.set_xlim(-1.22 * bound, 1.22 * bound)
        ax_plot.set_ylim(3.6, -0.55)
        ax_plot.set_yticks(range(4), [f"{r[0]} · n={r[4]}" for r in rows], fontsize=8.8)
        ax_plot.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold", pad=5)
        ax_plot.tick_params(axis="both", length=0, pad=3, labelsize=8.2)
        ax_plot.set_xlabel(unit, fontsize=8.5, labelpad=2)
        ax_plot.grid(axis="y", color="#e4ebef", lw=0.7)
        ax_plot.set_axisbelow(True)
        for spine in ax_plot.spines.values():
            spine.set_visible(False)
    ax.text(0.045, 0.085, "Squares: original paired worlds · circles: independent validation labels · whiskers: ±1.96 paired SE", color=MUTED, fontsize=8.2, va="center")
    ax.text(0.045, 0.052, "A tie in a finite simulation leaves open differences on other histories; intervals are Monte Carlo summaries, not field uncertainty.", color=MUTED, fontsize=8.0, va="center")
    save(fig, "paired.png")
def draw_sensitivity() -> None:
    fig, ax = canvas((11, 6.8))
    header(ax, "EXPLORATORY  /  SINGLE-FACTOR SENSITIVITY", "Sensitivity of the paired policy contrasts",
           f"Post hoc grids on {EXPL_P['n']} shared labels per cell; mean paired gains with ±1.96 SE; lines guide the eye")
    # Panel A: audit delay / price
    ax_a = fig.add_axes([0.085, 0.35, 0.39, 0.39])
    levels = EXPL_P["levels"]
    contexts_p = EXPL_P["contexts"]
    colors_p = [BLUE, TEAL]
    markers_p = ["o", "s"]
    for c_idx, context in enumerate(contexts_p):
        cells = [c for c in EXPL_P["cells"] if c["context"] == context]
        assert [c["value"] for c in cells] == levels
        offset = -0.035 if c_idx == 0 else 0.035
        ax_a.errorbar([i + offset for i in range(len(cells))],
                      [c["gain"][0] for c in cells],
                      yerr=[1.96 * c["gain"][1] for c in cells],
                      color=colors_p[c_idx], marker=markers_p[c_idx],
                      linestyle="-" if c_idx == 0 else "--", lw=1.6, capsize=3.5, ms=6,
                      label=f"Assumed fee {context:g}")
    ax_a.axhline(0, color=MUTED, lw=0.9)
    nz = [c for c in EXPL_P["cells"] if c["gain"][0] != 0][0]
    nz_idx = levels.index(nz["value"])
    ax_a.annotate(
        f"{fmt(nz['gain'][0])} (SE {fmt(nz['gain'][1])})\n{nz['arms_differ']}/{EXPL_P['n']} outputs differ",
        xy=(nz_idx + 0.035, nz["gain"][0]), xytext=(1.05, 0.0085),
        fontsize=7.4, color=TEAL, ha="center",
        bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.0, alpha=0.9),
        arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.8),
    )
    ax_a.text(0.02, -0.0090, "other five cells: 0 (SE 0)", fontsize=7.4, color=MUTED)
    ax_a.set_xticks(range(len(levels)), [str(v) for v in levels], fontsize=8.6)
    ax_a.set_xlim(-0.35, len(levels) - 0.55)
    ax_a.set_ylim(-0.012, 0.017)
    ax_a.set_xlabel("audit delay (ticks)", fontsize=8.8, labelpad=3)
    ax_a.set_ylabel("paired gain, utility per funding decision", fontsize=8.2)
    ax_a.set_title(f"A   Study I · audit delay (n={EXPL_P['n']}/cell)", loc="left", fontsize=9.3, fontweight="bold", pad=6)
    ax_a.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax_a.tick_params(length=0, pad=3, labelsize=8)
    ax_a.grid(axis="y", color="#e4ebef", lw=0.7)
    ax_a.set_axisbelow(True)
    for spine in ax_a.spines.values():
        spine.set_visible(False)

    # Panel B: registry grid
    ax_b = fig.add_axes([0.575, 0.35, 0.39, 0.39])
    levels_s = EXPL_S["levels"]
    contexts_s = EXPL_S["contexts"]
    colors_s = [BLUE, TEAL]
    markers_s = ["o", "s"]
    for c_idx, context in enumerate(contexts_s):
        cells = [c for c in EXPL_S["cells"] if c["context"] == context]
        assert [c["value"] for c in cells] == levels_s
        xs = range(len(cells))
        ax_b.errorbar(xs,
                      [c["gain"][0] for c in cells],
                      yerr=[1.96 * c["gain"][1] for c in cells],
                      color=colors_s[c_idx], marker=markers_s[c_idx],
                      linestyle="-" if c_idx == 0 else "--", lw=1.7, capsize=3.5, ms=6,
                      label=f"Policy assumes {context:g} negative")
        for i, c in enumerate(cells):
            if i in (0, len(cells) - 1):
                ax_b.text(i, c["gain"][0] + (0.044 if c_idx == 0 else -0.040),
                          f"{fmt(c['gain'][0])}", color=colors_s[c_idx], fontsize=7.2,
                          ha="center", va="bottom" if c_idx == 0 else "top",
                          bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.3, alpha=0.85))
    ax_b.axhline(0, color=MUTED, lw=0.9)
    ax_b.set_xticks(range(len(levels_s)), [f"{v:g}" for v in levels_s], fontsize=8.0)
    ax_b.set_xlim(-0.30, len(levels_s) - 0.70)
    ax_b.set_xlabel("true negative-report disclosure rate", fontsize=8.8, labelpad=3)
    ax_b.set_ylabel("paired gain, utility per multisite replication", fontsize=8.2)
    ax_b.set_title(f"B   Study II · disclosure rate (n={EXPL_S['n']}/cell)", loc="left", fontsize=9.3, fontweight="bold", pad=6)
    ax_b.legend(frameon=False, fontsize=7.5, loc="upper right")
    ax_b.tick_params(length=0, pad=3, labelsize=8)
    ax_b.grid(axis="y", color="#e4ebef", lw=0.7)
    ax_b.set_axisbelow(True)
    for spine in ax_b.spines.values():
        spine.set_visible(False)
    note = (
        f"Paired interactions: Study I {fmt(EXPL_P['interaction'][0])} (SE {fmt(EXPL_P['interaction'][1])}); "
        f"Study II {fmt(EXPL_S['interaction'][0])} (SE {fmt(EXPL_S['interaction'][1])}). "
        f"Grids reuse the {EXPL_P['n']} registered labels and were chosen after viewing outcomes; no multiplicity correction."
    )
    ax.text(0.045, 0.220, textwrap.fill(note, 128), color=INK, fontsize=8.3, va="top")
    ax.text(0.045, 0.145, "Y axes use each study's own utility unit and are not on a common scale.", color=MUTED, fontsize=7.9, va="center")
    save(fig, "sensitivity-forest.png")
def draw_evidence_layers() -> None:
    fig, ax = canvas((10, 8.2))
    header(ax, "EVIDENCE ALIGNMENT  /  THREE LAYERS", "Paired gains across three evidence layers",
           "Means with ±1.96 paired SE; panels in each study's own unit; positive favors the proposed policy")
    layout = [
        ("A   Study I · Priced and delayed overlap audit", "primary", PRIMARY, VALID["primary"], PUBLIC["studies"]["primary"], "net deployment utility per funding decision"),
        ("B   Study II · Registry-aware multisite replication", "second", SECOND, VALID["second"], PUBLIC["studies"]["second"], "net deployment utility per multisite replication"),
    ]
    axes = [fig.add_axes([0.235, 0.505, 0.56, 0.265]), fig.add_axes([0.235, 0.150, 0.56, 0.280])]
    for idx, (title, key, orig, val, pub, unit) in enumerate(layout):
        ax_plot = axes[idx]
        rows = []
        for phase in ("development", "mechanism", "stress"):
            srow = orig["phases"][phase]["summary"]
            rows.append((f"Original · {phase}", srow["n"], srow["delta"], srow["se"], "s", MUTED))
        for phase in ("mechanism", "stress"):
            block = val["phases"][phase]
            rows.append((f"Validation · {phase}", block["n"], block["gain"][0], block["gain"][1], "o", TEAL))
        for phase in ("mechanism", "stress", "restored"):
            block = pub["phases"][phase]
            rows.append((f"Prospective · {phase}", block["n"], block["gain"][0], block["gain"][1], "D", ORANGE))
        values = []
        for j, (label, n, mean, se, marker, color) in enumerate(rows):
            values.append((mean, se))
            ax_plot.errorbar(mean, j, xerr=1.96 * se, fmt=marker, color=color, ecolor=color,
                             capsize=3, lw=1.5, ms=5.8, zorder=3)
            if abs(mean) > 0:
                ax_plot.text(mean, j - 0.32, f"{signed(mean, 3)} (SE {fmt(se, 3)})",
                             ha="center", va="bottom", fontsize=6.5, color=INK,
                             bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.25, alpha=0.85))
        ax_plot.axvline(0, color=MUTED, lw=0.9)
        bound = max(abs(v) + 2 * s for v, s in values) or 1
        ax_plot.set_xlim(-1.12 * bound, 1.12 * bound)
        ax_plot.set_ylim(len(rows) - 0.35, -0.65)
        ax_plot.set_yticks(range(len(rows)), [f"{r[0]} · n={r[1]}" for r in rows], fontsize=7.8)
        ax_plot.set_title(title, loc="left", fontsize=9.8, color=INK, fontweight="bold", pad=5)
        ax_plot.tick_params(axis="both", length=0, pad=3, labelsize=7.6)
        ax_plot.set_xlabel(unit, fontsize=8.0, labelpad=2)
        ax_plot.grid(axis="y", color="#e4ebef", lw=0.6)
        ax_plot.set_axisbelow(True)
        for spine in ax_plot.spines.values():
            spine.set_visible(False)
        for boundary in (2.5, 4.5):
            ax_plot.axhline(boundary, color=RULE, lw=0.8, ls="--", zorder=0)
    ax.text(0.045, 0.075, "Squares: original paired worlds · circles: independent validation labels · diamonds: prospective replication labels", color=MUTED, fontsize=8.0, va="center")
    ax.text(0.045, 0.045, "Layers use separate labels and generators; they are aligned for comparison, not pooled as replications of one population.", color=MUTED, fontsize=8.0, va="center")
    save(fig, "evidence-layers.png")
# --------------------------------------------------------------------------- markdown & registry


def clean_text(s: str) -> str:
    return " ".join(s.split()).replace('"', "'")


def image_line(filename: str, label: str, caption: str, alt: str, width: str = "94%") -> str:
    return f"![{clean_text(caption)}](figures/{filename}){{#{label} width={width} fig-alt=\"{clean_text(alt)}\"}}"


def upsert_figure(chapter: Path, filename: str, line: str) -> None:
    text = chapter.read_text()
    lines = text.splitlines()
    tag = f"(figures/{filename})"
    matches = [i for i, row in enumerate(lines) if tag in row]
    if matches:
        for i in matches:
            lines[i] = line
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(line)
    chapter.write_text("\n".join(lines) + "\n")


def main() -> None:
    apply_style()
    FIG.mkdir(parents=True, exist_ok=True)
    draw_cover()
    draw_design()
    draw_plate1()
    draw_plate2()
    draw_plate3()
    draw_plate4()
    draw_panel5()
    draw_panel6()
    draw_panel7()
    draw_paired()
    draw_sensitivity()
    draw_evidence_layers()

    records = []

    def register(filename, label, caption, alt):
        records.append(
            {
                "filename": filename,
                "caption": clean_text(caption),
                "label": label,
                "metadata": {"alt_text": clean_text(alt)},
                "generated_by": "scripts/illustrate.py",
            }
        )

    plate_titles = [panel_spec(i)["title"] for i in range(1, 5)]
    for i in range(1, 5):
        caption = plate_caption(i)
        alt = plate_alt(i)
        name = f"00{chr(96 + i)}_plate.md"
        (PAPER / name).write_text(
            f"# {plate_titles[i - 1]}\n\n" + image_line(f"panel-{i}.png", f"fig:panel{i}", caption, alt, "100%") + "\n"
        )
        register(f"panel-{i}.png", f"fig:panel{i}", caption, alt)

    upsert_figure(PAPER / "03_results.md", "panel-5.png",
                  image_line("panel-5.png", "fig:panel5", panel5_caption(), panel5_alt()))
    register("panel-5.png", "fig:panel5", panel5_caption(), panel5_alt())

    upsert_figure(PAPER / "03_results.md", "panel-6.png",
                  image_line("panel-6.png", "fig:panel6", panel6_caption(), panel6_alt()))
    register("panel-6.png", "fig:panel6", panel6_caption(), panel6_alt())

    upsert_figure(PAPER / "05_reproducibility.md", "panel-7.png",
                  image_line("panel-7.png", "fig:panel7", panel7_caption(), panel7_alt()))
    register("panel-7.png", "fig:panel7", panel7_caption(), panel7_alt())

    upsert_figure(PAPER / "02_methods.md", "design-schematic.png",
                  image_line("design-schematic.png", "fig:design", design_caption(), design_alt()))
    register("design-schematic.png", "fig:design", design_caption(), design_alt())

    upsert_figure(PAPER / "03_results.md", "sensitivity-forest.png",
                  image_line("sensitivity-forest.png", "fig:sensitivity", sensitivity_caption(), sensitivity_alt()))
    register("sensitivity-forest.png", "fig:sensitivity", sensitivity_caption(), sensitivity_alt())

    upsert_figure(PAPER / "03_results.md", "evidence-layers.png",
                  image_line("evidence-layers.png", "fig:evidence", evidence_caption(), evidence_alt()))
    register("evidence-layers.png", "fig:evidence", evidence_caption(), evidence_alt())

    upsert_figure(PAPER / "04_discussion.md", "paired.png",
                  image_line("paired.png", "fig:paired", paired_caption(), paired_alt(), "100%"))
    register("paired.png", "fig:paired", paired_caption(), paired_alt())

    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {
                "schema_version": "template-infrastructure-figure-registry-v1",
                "figures": records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )

    config_path = PAPER / "config.yaml"
    config = yaml.safe_load(config_path.read_text())
    config["publication"] = {"release_status": "published", "doi": PUBLICATION["doi"]}
    config["paper"]["cover"]["alt"] = PUBLICATION["alt"]
    assert config["paper"]["title"] == PUBLICATION["title"]
    config_path.write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=1000)
    )

    out = ROOT / "output/figures"
    out.mkdir(exist_ok=True, parents=True)
    for path in FIG.iterdir():
        if path.suffix in (".png", ".json"):
            shutil.copyfile(path, out / path.name)


if __name__ == "__main__":
    main()
