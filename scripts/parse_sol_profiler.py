"""Archive or inspect paired EU5 script profiler exports. Run with --help for usage."""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
LOGS = Path.home() / "Documents/Paradox Interactive/Europa Universalis V/logs"
NAMES = ("profiling.csv", "profiling_roots.csv")
HEADER = ("File Location;Bottleneck Time;Call Count;Max Time;Min Time;Self Time;"
          "Total Time;Average Time (Inclusive);Average Time (Exclusive)").split(";")
SOL = re.compile(r"(?:^|[/_])sol[_.]", re.I)
OBS = re.compile(r"(?:^|[/_])sol_(?:obs_|obsession|fashion)", re.I)
ECONOMY_ACTIONS = "common/on_action/SOL_economy_on_actions.txt"
GOODS = ("coffee", "tea", "tobacco")
SCOPES = {"vanilla": "Vanilla (原版)", "sol_other": "SOL（不含痴迷）",
          "sol": "SOL（总计）", "obsession": "Obsession / Fashion（痴迷）"}
ACCOUNTING = ("**Grouped Entry BN Sum** (Σ `profiling.csv` BN, 108 index) — "
              "入口表 BN 汇总（含少量嵌套重叠，用于横向对比各模块总瓶颈体量，不可直接等同精确帧时间占比）。 "
              "All Entries counts each entry row once. SOL total includes Fashion. Vanilla covers "
              "non-SOL files in this run and may include other mods.\n\n"
              "**Single-entry spike** measures the largest row across the capture. Vanilla spreads "
              "work across thousands of entries. SOL concentrates work in pulses, including the "
              "yearly `sol_ai_yearly_pop_demand_pulse` and monthly `sol_obs_monthly_pulse`. "
              "BN and Total include children. "
              "Multithreaded Σ Self from `profiling_roots.csv` is an auxiliary reference. "
              "Ratios use the same metric within each run. U is the undeclared CSV unit.")


def bucket(file):
    if OBS.search(file):
        return "obsession"
    return "sol_other" if SOL.search(file) else "vanilla"


def multiple(value, baseline):
    return value / baseline if baseline and value is not None else None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, data, pretty=False, exclusive=False):
    with path.open("x" if exclusive else "w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(data, ensure_ascii=False, indent=2 if pretty else None,
                                allow_nan=False) + "\n")


def source_index(files):
    """Freeze declaration candidates so re-parsing does not depend on later builds."""
    index = {}
    for file in sorted(files):
        if file != ECONOMY_ACTIONS and not OBS.search(file):
            continue
        for stage in ("in_game", "main_menu"):
            root = ROOT / "src/stable" / stage
            path = (root / file).resolve()
            if path.is_relative_to(root) and path.is_file():
                break
        else:
            continue
        raw = path.read_bytes()
        labels = {}
        index[file] = {"sha256": sha(raw), "labels": labels}
        symbol = None
        lines = raw.decode("utf-8-sig").splitlines()
        for n, line in enumerate(lines, 1):
            match = re.match(r"^(?:REPLACE:)?([\w.]+)\s*=\s*\{", line)
            if match:
                symbol = match[1]
                labels[str(n)] = symbol
                comments = 0
                current = "unknown"
            elif line.startswith("}"):
                symbol = None
            elif symbol and "/situations/" in file:
                field = re.match(r"^\t(\w+)\s*=\s*\{", line)
                if field:
                    labels[str(n)] = symbol + "." + field[1]
            elif symbol == "sol_obs_month_step" and n < len(lines):
                # In this generated body the exported positions skip comment lines.
                # Cross-check the branch against all three per-good update counts.
                if line.lstrip().startswith("#"):
                    comments += 1
                elif line.strip() == "sol_obs_sync_centers = yes" and lines[n].strip() == "if = {":
                    labels[str(n - comments + 1)] = "cycle (inferred)"
                elif line == "\t\tevery_country = {":
                    # The first loop updates countries, the second recounts hot nodes.
                    if previous.startswith("# Phase 2:"):
                        current = next((g for g in GOODS if "sol_obs_update_country_" + g in lines[n]), "unknown")
                        labels[str(n - comments)] = "country loop " + current
                    elif previous.startswith("set_global_variable") and "resolved_countries_" in previous:
                        labels[str(n - comments)] = "recount " + current
            previous = line.strip()
    return index


def read_rows(raw):
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";", strict=True)
    if next(reader, None) != HEADER:
        raise ValueError("Unexpected EU5 profiler header")
    rows = []
    for i, fields in enumerate(reader, 2):
        if len(fields) != len(HEADER):
            raise ValueError(f"Bad field count at row {i}")
        op, location = fields[0].split(" @ ", 1)
        file, line = location.rsplit(":", 1)
        times = [Decimal(x) * 1000 for x in fields[1:2] + fields[3:]]
        if any(t != int(t) for t in times):
            raise ValueError(f"Unrecognized time precision at row {i}")
        bn, high, low, own, total, avg, excl = map(int, times)
        rows.append(dict(row=i, file=file, line=int(line), op=op, calls=int(fields[2]),
                         bottleneck_mU=bn, total_mU=total, self_mU=own, max_mU=high, min_mU=low,
                         avg_incl_mU=avg, avg_excl_mU=excl))
    if not rows:
        raise ValueError("Empty profiler export")
    return rows


def percent(n, d):
    return round(100 * n / d, 7) if d and n is not None else None


def mean(t, count):
    return round(t * 1000 / count, 6) if count else None


def by_bottleneck(r):
    return (-r["bottleneck_mU"], -r["total_mU"], not r.get("label"), r["row"])


def timing(r):
    return {key: r.get(key) for key in ("row", "bottleneck_mU", "total_mU", "self_mU",
                                        "bottleneck_pct_total", "calls", "mean_bottleneck_uU",
                                        "mean_incl_uU", "mean_self_uU", "max_mU")}


def summarize(views, manifest):
    summary, detail = (views[name] for name in NAMES)
    by_file = Counter()
    by_op = Counter()
    for r in detail:
        by_file[r["file"]] += r["self_mU"]
        by_op[r["op"]] += r["self_mU"]
    world = sum(by_file.values())
    self_by_bucket = Counter()
    for file, value in by_file.items():
        self_by_bucket[bucket(file)] += value
    obs = self_by_bucket["obsession"]
    sol = self_by_bucket["sol_other"] + obs
    sources = manifest.get("source_index")
    if sources is None:
        sources = source_index(by_file)
    for rows in views.values():
        for r in rows:
            r["bottleneck_pct_total"] = percent(r["bottleneck_mU"], r["total_mU"])
            if r["file"] == ECONOMY_ACTIONS or OBS.search(r["file"]):
                labels = sources.get(r["file"], {}).get("labels", {})
                r["label"] = labels.get(str(r["line"]))
            if OBS.search(r["file"]):
                r["mean_bottleneck_uU"] = mean(r["bottleneck_mU"], r["calls"])
                r["mean_incl_uU"] = mean(r["total_mU"], r["calls"])
                r["mean_self_uU"] = mean(r["self_mU"], r["calls"])
                r["self_pct_all"] = percent(r["self_mU"], world)
                r["self_pct_sol"] = percent(r["self_mU"], sol)
                r["inclusive_pct_all"] = percent(r["total_mU"], world)
                r["inclusive_pct_sol"] = percent(r["total_mU"], sol)

    def pulse(rows):
        return sorted((r["calls"], r["bottleneck_mU"], r["total_mU"], r["self_mU"]) for r in rows
                      if r.get("label") == "sol_obs_monthly_pulse" and r["op"] == "on_actions (effect)")

    if pulse(summary) != pulse(detail):
        raise ValueError("Monthly pulse differs between exports. Check for mixed runs.")

    def unique(label, op="effect"):
        hits = [r for r in focus if r["label"] == label and r["op"] == op]
        return hits[0] if len(hits) == 1 else {}

    focus = [r for r in detail if OBS.search(r["file"])]
    month = unique("sol_obs_month_step")
    months = month.get("calls")
    passes = {g: unique("sol_obs_service_" + g).get("calls") for g in GOODS}
    cycle = unique("cycle (inferred)")
    valid = (months and cycle.get("calls") == months
             and all(v is not None for v in passes.values()) and sum(passes.values()) == months
             and all(unique("country loop " + g).get("calls") == passes[g] for g in GOODS))
    if not valid:
        for r in focus:
            if (r["label"] or "").startswith(("cycle ", "country loop ", "recount ")):
                r["label"] = None
    # Keep one observed row per group. Even entries can overlap other entries.
    def leaders(field):
        best = {}
        for r in detail:
            key = r[field]
            if key not in best or by_bottleneck(r) < by_bottleneck(best[key]):
                best[key] = r
        return sorted(best.values(), key=by_bottleneck)

    def group(lead, own, in_sol=True):
        return dict(largest_bottleneck_row=lead, self_mU=own, self_pct_all=percent(own, world),
                    self_pct_sol=percent(own, sol) if in_sol else None)

    ordered = leaders("file")
    # Keep detail leaders for the file/operation drilldown. Compare like-for-like
    # entry leaders across groups, even when a shared detail helper ranks higher.
    scopes = {"all": group(ordered[0], world, False)}
    all_bn = sum(r["bottleneck_mU"] for r in summary)
    scopes["all"].update(entry_count=len(summary), grouped_entry_bn_mU=all_bn)
    hotspots = {}
    entry_groups = {key: [] for key in SCOPES}
    for row in sorted(summary, key=by_bottleneck):
        key = bucket(row["file"])
        entry_groups[key].append(row)
        if key != "vanilla":
            entry_groups["sol"].append(row)
    for key, rows in entry_groups.items():
        members = {"sol_other", "obsession"} if key == "sol" else {key}
        lead = next((r for r in ordered if bucket(r["file"]) in members), None)
        scope = group(lead, sum(self_by_bucket[k] for k in members), key != "vanilla")
        hotspots[key] = rows[:12]
        scope["largest_entry"] = rows[0] if rows else None
        scope["entry_bn_mU"] = rows[0]["bottleneck_mU"] if rows else None
        # Count each entry once within a bucket. The inclusive readings can overlap.
        volume = sum(r["bottleneck_mU"] for r in rows) if rows else None
        scope.update(entry_count=len(rows), grouped_entry_bn_mU=volume,
                     overlapping_entry_index_mU=volume,  # legacy JSON key
                     entry_bn_pct_all=percent(volume, all_bn))
        scopes[key] = scope
    for key in SCOPES:
        scope = scopes[key]
        scope["entry_bn_pct_vanilla"] = percent(scope["grouped_entry_bn_mU"],
                                                scopes["vanilla"]["grouped_entry_bn_mU"])
        scope["vs_vanilla"] = {field: multiple(scope[field], scopes["vanilla"][field])
                               for field in ("grouped_entry_bn_mU", "entry_bn_mU", "self_mU",
                                             "overlapping_entry_index_mU")}
    ranked = sorted(focus, key=by_bottleneck)
    metrics = dict(year=manifest.get("year"), label=manifest.get("label"),
                   scopes=scopes, months=months, passes=passes,
                   pulse_calls=unique("sol_obs_monthly_pulse", "on_actions (effect)").get("calls"),
                   january_calls=unique("sol_obs_annual_telemetry").get("calls"),
                   month=timing(month), cycle=timing(cycle if valid else {}),
                   sync=timing(unique("sol_obs_sync_centers")),
                   # Retain flat fields for existing consumers of parsed archives.
                   all_self_mU=world, sol_self_mU=sol, obsession_self_mU=obs,
                   obsession_pct_all=percent(obs, world), obsession_pct_sol=percent(obs, sol),
                   month_total_mU=month.get("total_mU"), month_mean_uU=month.get("mean_incl_uU"),
                   cycle_total_mU=cycle.get("total_mU") if valid else None,
                   sync_total_mU=unique("sol_obs_sync_centers").get("total_mU"),
                   goods={})
    for g in GOODS:
        metrics["goods"][g] = {}
        for stage in ("country loop", "update_country", "update_market", "export_contact",
                      "service", "service_node", "recount"):
            label = stage + " " + g if stage in ("country loop", "recount") else "sol_obs_" + stage + "_" + g
            metrics["goods"][g][stage] = timing(unique(label))
    return dict(accounting=ACCOUNTING, units="U is undeclared. mU = 0.001 U, uU = 0.000001 U.",
                metrics=metrics, entries={k: len(v) for k, v in views.items()}, entry_hotspots=hotspots,
                obsession_hotspots=dict(by_bottleneck=ranked[:12],
                                         by_self=sorted(ranked, key=lambda r: -r["self_mU"])[:12],
                                         entries_by_bottleneck=entry_groups["obsession"]),
                files_by_bottleneck={r["file"]: group(r, by_file[r["file"]], bool(SOL.search(r["file"])))
                                     for r in ordered},
                operations_by_bottleneck={r["op"]: group(r, by_op[r["op"]], False) for r in leaders("op")},
                self_mU_by_file=dict(by_file.most_common()), self_mU_by_operation=dict(by_op.most_common()),
                source_hashes={k: v["sha256"] for k, v in sources.items()}, views=views)


def fmt(x):
    return "—" if x is None else f"{x / 1000:.3f}"


def pct(x):
    return "—" if x is None else f"{x:.4f}%"


def number(x):
    return "—" if x is None else f"{x:.3f}"


def ratio(x):
    return "—" if x is None else f"{x:.4f}×"


def benchmark(scope, field):
    if scope[field] is None:
        return "—"
    return f'{fmt(scope[field])} ({ratio(scope["vs_vanilla"][field])})'


def run_label(m):
    if m.get("year") is not None:
        return str(m["year"])
    return f'{m["label"]} (year TBD)' if m.get("label") else "unlabelled capture"


def entry_ref(row):
    if not row:
        return "—"
    name = row.get("label") or Path(row["file"]).name
    return f'`{name} L{row["line"]}` · {row["op"]} #{row["row"]}'


def table(headers, rows):
    def line(cells):
        return "| " + " | ".join(map(str, cells)) + " |"
    return "\n".join([line(headers), "|" + "---|" * len(headers), *(line(row) for row in rows)])


def headline(runs):
    headers = ["Scope", "Grouped Entry BN Sum U", "% vs Vanilla", "% of All Entries",
               "Entries", "Peak single-entry BN U (× Vanilla)", "Peak entry · CSV row",
               "Multithreaded Σ Self U (auxiliary, × Vanilla)"]
    rows = []
    for run, m in runs:
        prefix = [run, m["months"] or "—"] if run else []
        for key, label in SCOPES.items():
            s = m["scopes"][key]
            rows.append([*prefix, label, fmt(s["grouped_entry_bn_mU"]), pct(s["entry_bn_pct_vanilla"]),
                         pct(s["entry_bn_pct_all"]), f'{s["entry_count"]:,}', benchmark(s, "entry_bn_mU"),
                         entry_ref(s["largest_entry"]), benchmark(s, "self_mU")])
    return table((["Run", "Months"] if runs[0][0] else []) + headers, rows) + "\n\n" + ACCOUNTING


def hotspot_table(top):
    columns = ("vanilla", "sol_other", "obsession")

    def hotspot(key, i):
        if i >= len(top[key]):
            return "—"
        r = top[key][i]
        return f'**{fmt(r["bottleneck_mU"])}** {entry_ref(r)}'

    return "### Top 12 entries by Bottleneck Time · U · profiling.csv\n\n" + table(
        ["Rank", *(SCOPES[k] for k in columns)],
        ([i + 1, *(hotspot(k, i) for k in columns)] for i in range(max(len(top[k]) for k in columns))))


GROUP_COLUMNS = ["Largest Bottleneck U", "Row Total U", "Row Self U", "BN / Total", "Σ Self U",
                 "Self / all", "Self / SOL", "Detail row"]


def group_cells(group, show_file=True):
    r = group["largest_bottleneck_row"] or {}
    ref = "—"
    if r:
        source = (r.get("label") or Path(r["file"]).name) + " " if show_file else ""
        ref = f'{r["row"]} · {source}L{r["line"]}'
    return [fmt(r.get("bottleneck_mU")), fmt(r.get("total_mU")), fmt(r.get("self_mU")),
            pct(r.get("bottleneck_pct_total")), fmt(group["self_mU"]), pct(group["self_pct_all"]),
            pct(group["self_pct_sol"]), ref]


def detail_table(scopes):
    labels = {**SCOPES, "all": "Total script"}
    return table(["Scope", *GROUP_COLUMNS],
                 ([label, *group_cells(scopes[k])] for k, label in labels.items()))


def report(data):
    m = data["metrics"]
    summary, detail = (data["views"][name] for name in NAMES)
    files = data["files_by_bottleneck"]
    focus = [r for r in detail if OBS.search(r["file"])]
    hot = data["obsession_hotspots"]
    entry = hot["entries_by_bottleneck"]
    lines = []
    add = lines.append

    def rows_table(rows):
        headers = ["CSV row", "Declaration or source", "Operation", "Bottleneck U", "Total U", "Self U",
                   "BN / Total", "Calls", "Mean BN µU", "Mean Total µU", "Max U", "Self / all", "Self / SOL"]
        add("\n" + table(headers, (
            [r["row"], f'`{r["label"] or Path(r["file"]).name} L{r["line"]}`', r["op"],
             fmt(r["bottleneck_mU"]), fmt(r["total_mU"]), fmt(r["self_mU"]), pct(r["bottleneck_pct_total"]),
             f'{r["calls"]:,}', number(r["mean_bottleneck_uU"]), number(r["mean_incl_uU"]),
             fmt(r["max_mU"]), pct(r["self_pct_all"]), pct(r["self_pct_sol"])] for r in rows)))

    def file_table(names):
        add("\n" + table(["Source file", *GROUP_COLUMNS],
                         ([f"`{f}`", *group_cells(files[f], show_file=False)] for f in names)))

    scopes = m["scopes"]

    add(f'# Fashion diffusion · {run_label(m)}\n')
    add('## Bottleneck Time · total volume vs Vanilla (原版)\n')
    add(headline([(None, m)]))
    add("\n" + hotspot_table(data["entry_hotspots"]))
    step = m["month"]["bottleneck_mU"]
    if step is not None:
        add(f'\n`sol_obs_month_step` (detail) **{fmt(step)} U BN** · '
            f'{ratio(multiple(step, scopes["vanilla"]["entry_bn_mU"]))} vs largest Vanilla entry. '
            'The pulse already includes this step.')
    add('\n### Detail leaders · profiling_roots.csv\n')
    add(detail_table(scopes))
    add('\nBN / Total compares the two inclusive measurements on the same row. '
        'Use Bottleneck to prioritize tick-speed investigations. The exports identify neither threads '
        'nor wall-clock stalls. A large Total with a low BN ratio signals less bottleneck exposure.')
    add(f'\nThe year is supplied externally. The CSVs contain no dates. '
        f'Monthly pulses **{m["pulse_calls"] or "—"}** · '
        f'Monthly steps **{m["months"] or "unresolved"}** · January telemetry calls **{m["january_calls"] or "—"}** · '
        + " · ".join(f"{g} passes **{v or '—'}**" for g, v in m["passes"].items()))
    add(f'\nThe exports contain {len(summary):,} entry rows (profiling.csv) and '
        f'{len(detail):,} detail rows (profiling_roots.csv), including {len(focus):,} Fashion detail rows. '
        'U denotes the undeclared raw unit, µU one millionth. Means divide Bottleneck or Total by calls. '
        'Max is the CSV Max Time. Rounding can hide work. CSV rows distinguish repeated source locations.')
    add('\n## Monthly diffusion\n')
    add('The monthly pulse, immediate wrapper and month step observe the same work. '
        'The nested cycle rotates one good per month. Its inferred positions skip comment-only lines '
        'inside the declaration. Each country loop includes its update helper. '
        'Visits and node calls can repeat entities.')
    if m["month"]["bottleneck_mU"] and m["cycle"]["bottleneck_mU"] is not None:
        fraction = percent(m["cycle"]["bottleneck_mU"], m["month"]["bottleneck_mU"])
        add(f'\nThe cycle accounts for **{pct(fraction)}** of month-step Bottleneck. '
            f'Center synchronization records {fmt(m["sync"]["bottleneck_mU"])} U Bottleneck '
            f'and {fmt(m["sync"]["total_mU"])} U Total.')
        loops = [r for r in focus if r["op"] == "effect" and (r["label"] or "").startswith("country loop ")]
        largest = min(loops, key=by_bottleneck)
        add(f'\nThe largest country loop is `{largest["label"]}` with '
            f'**{fmt(largest["bottleneck_mU"])} U Bottleneck**, {fmt(largest["total_mU"])} U Total '
            f'and {fmt(largest["self_mU"])} U Self over {largest["calls"]:,} passes.')
    visible = next((r for r in entry if (r["label"] or "").endswith(".visible")), None)
    if visible:
        add(f'\nThe highest-Bottleneck visibility entry is `{visible["label"]}` '
            f'with {visible["calls"]:,} checks, **{fmt(visible["bottleneck_mU"])} U Bottleneck**, '
            f'{fmt(visible["total_mU"])} U Total and {fmt(visible["self_mU"])} U Self. '
            'Shared helpers can include other callers. Track visibility separately from diffusion.')
    key = ["sol_obs_month_step", "sol_obs_sync_centers", "sol_obs_stage_center", "sol_obs_install_center",
           "cycle (inferred)", "sol_obs_annual_telemetry"]
    for g in GOODS:
        key += ["country loop " + g, "sol_obs_update_country_" + g, "sol_obs_update_market_" + g,
                "sol_obs_export_contact_" + g, "sol_obs_service_" + g, "sol_obs_service_node_" + g, "recount " + g]
    rows_table([r for label in key for r in focus if r["label"] == label and r["op"] == "effect"])
    absent = [g for g in GOODS if m["goods"][g]["service_node"]["calls"] is None]
    if absent:
        add('\nNo matching node-service declaration for ' + ', '.join(absent) + '.')
    add('\nCheck node calls, export cost and country work '
        'per pass as diffusion grows. Separate situation visibility from panel rendering. '
        'If a later dump accumulates previous months, isolate the window before comparing years.')
    add('\n## Detail hotspots by Bottleneck Time\n')
    add('Nested rows can describe the same bottleneck. Use the source and call counts to trace it.')
    rows_table(hot["by_bottleneck"])
    add('\n## Detail hotspots by multithreaded Self')
    rows_table(hot["by_self"])
    add('\n## Entry view · profiling.csv · ranked by Bottleneck\n')
    add('These alternate observations overlap detail. Trigger counts include visibility checks. '
        'On-action event wrappers alone do not establish that a dedicated event fired.')
    rows_table(entry)
    add('\n## Sources ranked by largest Bottleneck row\n')
    add('Classification uses SOL filename tokens and the SOL_obs, SOL_obsession and SOL_fashion prefixes. '
        'Shared callbacks can include work outside diffusion. File ownership cannot establish causality.')
    file_table([f for f in files if OBS.search(f)])
    add('\n## Other SOL and vanilla context\n')
    add('The three economic baseline categories are location-level base computation, country solver '
        'and substitution-group computation. The A, B and C effect files are source hotspots. '
        'Mixed files prevent an exact split into those categories. The exports lack save populations, '
        'controller settings and per-country cadence for a whole-save cost model.')
    add('\n### Top other SOL files')
    file_table([f for f in files if SOL.search(f) and not OBS.search(f)][:10])
    add('\n### Top Vanilla (原版) files · non-SOL candidates')
    file_table([f for f in files if not SOL.search(f)][:10])
    add('\n## Additional detail · profiling_roots.csv\n')
    add('Named effects, values, triggers, situation fields and event wrappers follow. '
        'The JSON preserves every node, including unnamed expressions, all original timing fields '
        'in thousandths of U, operation types and per-row means for Fashion.')
    for title, pattern in [("Event files", r"^events/"), ("GUI or map modes", r"gui/|map_modes?/|\.gui$"),
                           ("Fashion-prefixed files", r"sol_fashion")]:
        add(f'\n{title} · {sum(bool(re.search(pattern, r["file"], re.I)) for r in focus):,} detail rows.')
    rows_table(sorted([r for r in focus if (r["label"] and r["label"] not in key)
                       or r["op"].startswith("event (")], key=by_bottleneck))
    return "\n".join(lines) + "\n"


def capture_pair(src, year, label=None):
    paths = [src / name for name in NAMES]
    stats = [p.stat() for p in paths]
    raw = [p.read_bytes() for p in paths]
    for path, st, buf in zip(paths, stats, raw):
        if st.st_mtime_ns != path.stat().st_mtime_ns or len(buf) != st.st_size:
            raise ValueError(f"Export changed during capture at {path}")
    stamp = datetime.fromtimestamp(stats[-1].st_mtime).astimezone()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, encoding="utf-8").strip()

    manifest = dict(year=year, year_basis="User-supplied label. Neither CSV contains an in-game timestamp.",
                    observed_date_range=None, git_head=git("rev-parse", "HEAD"),
                    git_dirty=bool(git("status", "--porcelain")), files={})
    if label:
        manifest.update(label=label, display_label=run_label({"label": label}),
                        year_basis="Year pending. Neither CSV contains an in-game timestamp.",
                        source_basis="Existing archived pair. Git and stable source index describe the "
                                     "workspace at indexing time. The deployed build was not inspected.",
                        indexed_at=datetime.now().astimezone().isoformat())
    for path, st, buf in zip(paths, stats, raw):
        manifest["files"][path.name] = dict(source_path=str(path.resolve()),
            source_mtime=datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(
                timespec="seconds" if label else "auto"),
            size_bytes=len(buf), sha256=sha(buf))
    return manifest, raw, stamp


def archive(src, year, series):
    manifest, raw, stamp = capture_pair(src, year)
    dest = series / f"prof_{year}_{stamp:%Y%m%d_%H%M%S}"
    dest.mkdir(parents=True)
    for name, buf in zip(NAMES, raw):
        with (dest / name).open("xb") as stream:
            stream.write(buf)
    manifest["archived_at"] = datetime.now().astimezone().isoformat()
    write_json(dest / "manifest.json", manifest, pretty=True)
    return dest


def parse(folder, capture=False, init_label=None):
    path = folder / "manifest.json"
    if init_label is not None:
        if path.exists():
            raise FileExistsError(path)
        if not init_label.strip():
            raise ValueError("An archive label is required")
        manifest, raw, _ = capture_pair(folder, None, init_label)
        capture = True
    else:
        manifest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        raw = [(folder / name).read_bytes() for name in NAMES]
    views = {}
    for name, buf in zip(NAMES, raw):
        if manifest:
            meta = manifest["files"][name]
            if len(buf) != meta["size_bytes"] or sha(buf) != meta["sha256"].lower():
                raise ValueError(f"Archive integrity check failed for {name}")
        views[name] = read_rows(buf)
    if capture and "source_index" not in manifest:
        manifest["source_index"] = source_index({r["file"] for rows in views.values() for r in rows})
    data = summarize(views, manifest)
    if capture:
        manifest["observed_counts"] = {k: data["metrics"][k] for k in
                                       ("pulse_calls", "months", "passes", "january_calls")}
        write_json(path, manifest, pretty=True, exclusive=init_label is not None)
    md = report(data)
    write_json(folder / "parsed.json", data)
    (folder / "summary.md").write_text(md, encoding="utf-8", newline="\n")
    print(folder)


def diffusion_table(runs):
    rows = []
    for run, m in runs:
        for g in GOODS:
            stages = m["goods"][g]

            def visits(stage):
                calls = stages[stage]["calls"]
                passes = m["passes"][g]
                if calls is None or not passes:
                    return "—"
                return f"{calls:,} ({calls / passes:,.2f})"

            rows.append([run, g, m["passes"][g] or "—", visits("update_country"),
                         fmt(stages["country loop"]["bottleneck_mU"]), visits("update_market"),
                         fmt(stages["update_market"]["bottleneck_mU"]), fmt(stages["export_contact"]["bottleneck_mU"]),
                         fmt(stages["service"]["bottleneck_mU"]), visits("service_node"),
                         fmt(stages["service_node"]["bottleneck_mU"])])
    return table(["Run", "Good", "Passes", "Countries", "Loop BN", "Markets", "Market BN",
                  "Export BN", "Service BN", "Nodes", "Node BN"], rows)


def compare(series):
    paths = sorted(series.glob("prof_*/parsed.json"))
    if not paths:
        raise ValueError("No parsed archives in series")
    runs = []
    notes = []
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        m = data["metrics"]
        scopes = m.get("scopes", {})
        if any("entry_bn_pct_all" not in scopes.get(k, {}) for k in SCOPES):
            raise ValueError(f"Reparse {path.parent} before comparing Bottleneck Time vs Vanilla")
        run = run_label(m)
        runs.append((run if m.get("label") else path.parent.name, m))

        def monthly(value):
            return number(value / m["months"]) if m["months"] and value is not None else "—"

        step = m["month"]
        nodes = " / ".join(str(m["goods"][g]["service_node"]["calls"] or "—") for g in GOODS)
        notes.append(f'## {run} · `{path.parent.name}`\n\n'
                     f'Monthly pulses {m["pulse_calls"] or "—"} · steps {m["months"] or "—"} · '
                     f'January telemetry {m["january_calls"] or "—"}\n\n'
                     f'Month step BN / Total / Self (mU/month) · {monthly(step["bottleneck_mU"])} / '
                     f'{monthly(step["total_mU"])} / {monthly(step["self_mU"])} · '
                     f'Obs Σ Self {monthly(m["obsession_self_mU"])} mU/month · Node calls C/T/Tob {nodes}\n\n'
                     f'{hotspot_table(data["entry_hotspots"])}\n\n'
                     f'Detail leaders · profiling_roots.csv\n\n{detail_table(scopes)}')
    print("## Bottleneck Time · total volume vs Vanilla (原版)\n")
    print(headline(runs))
    print("\n## Monthly diffusion · BN in U over the capture\n")
    print(diffusion_table(runs))
    print("\nCountries, markets and nodes show calls (mean per pass). Entities can repeat. "
          "Service includes node work. A dash means no resolved observation. "
          "Check window lengths and cumulative captures before comparing years.\n")
    print("\n\n".join(notes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Archive folder, or series directory with --archive or --compare")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--archive", type=int, metavar="YEAR", help="Copy and parse a new pair from EU5 logs")
    mode.add_argument("--init-archive", metavar="LABEL",
                      help="Index an existing CSV pair in place with year pending. Refuses an existing manifest")
    mode.add_argument("--compare", action="store_true", help="Print a Markdown comparison of parsed runs")
    parser.add_argument("--source", type=Path, default=LOGS, help="Input logs folder for --archive")
    args = parser.parse_args()
    folder = args.folder.resolve()
    if args.compare:
        compare(folder)
        return
    if not folder.is_relative_to(ROOT) or folder.is_relative_to(LOGS.parent):
        parser.error("Choose an archive destination inside the project")
    if args.archive is not None:
        folder = archive(args.source, args.archive, folder)
    parse(folder, capture=args.archive is not None, init_label=args.init_archive)


if __name__ == "__main__":
    main()
