"""Summarize Obsession diffusion and SOL economic coupling from an EU5 observer save.

Plaintext saves are read directly. Packed saves require an EU5-capable
Rakaly CLI on PATH (https://github.com/rakaly/cli).
"""

from __future__ import annotations

import argparse
import csv
import json
import mmap
import re
import shutil
import subprocess
import sys
import tempfile
from math import fsum
from pathlib import Path
from statistics import mean, median

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.eu5_save_parser.parser import SAVE_HEADER, SaveFormatError, decode_jomini_fixed_point


GOODS = ("coffee", "tea", "tobacco")
COUPLED_AND_PEER_GOODS = (*GOODS, "wine", "cocoa", "beer", "liquor")
COUPLED_GOOD_PATTERN = "|".join(COUPLED_AND_PEER_GOODS).encode()
OUTCOMES = {-1: "reject", 0: "tradition", 1: "obsession"}
OUTCOME_COHORTS = {value: f"outcome_{name}" for value, name in OUTCOMES.items()}
TOP_COUNTRY_FIELDS = {
    "outcome": "sol_obs_outcome",
    "sub_multiplier": "sol_sub_multiplier",
    "sub_size": "sol_sub_size",
    "good_effective": "sol_good_effective",
}
GLOBALS = (
    "sol_obs_initialized", "sol_obs_month", "sol_obs_coffee_origin_month",
    "sol_obs_tea_pivot_total",
)
RECORD = re.compile(rb"(?m)^([ \t]*)(\d+)[ \t]*=[ \t]*\{[ \t]*\r?$")
DATABASE_PREFIX = re.compile(rb"(?m)\s*(?:^[ \t]*\d+[ \t]*=[ \t]*none[ \t]*\r?$\s*)*")
TOP_LEVEL = re.compile(rb"\n[a-zA-Z_]\w*[ \t]*=[ \t]*\{")
VARIABLE_ENTRY = (
    rb'(?m)^([ \t]*)flag[ \t]*=[ \t]*"?(%s)"?[ \t]*\r?\n'
    rb'\1data[ \t]*=[ \t]*\{\s*type\s*=\s*"?value"?'
    rb'(?:\s+identity\s*=\s*(-?\d+))?\s*\}'
)
OBSESSION_VARIABLE_PATTERN = rb'sol_obs_[a-z0-9_]+'
VARIABLE = re.compile(VARIABLE_ENTRY % OBSESSION_VARIABLE_PATTERN)
COUNTRY_VARIABLE = re.compile(VARIABLE_ENTRY % (
    OBSESSION_VARIABLE_PATTERN
    + rb'|sol_(?:sub_(?:multiplier|size)|good_effective)_(?:' + COUPLED_GOOD_PATTERN + rb')'
))
MARKET_GOOD_TOKEN = re.compile(
    rb'"(?:[^"\\]|\\.)*"|#[^\r\n]*|(?P<brace>[{}])'
    rb'|(?<![^\s{}])(?P<breakdown>demanded|taken)\s*=\s*\{'
    rb'|(?<![^\s{}])(?P<field>price|supply|demand|Pops)\s*=\s*'
    rb'(?P<number>[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(?=\s|[{}#]|$)'
)
ACTIVE_LIST = re.compile(
    rb'(?m)^([ \t]*)name[ \t]*=[ \t]*"?sol_obs_active_(coffee|tea|tobacco)"?[ \t]*\r?\n'
    rb'((?:\1item[ \t]*=[ \t]*\{[^{}]*\}[ \t]*\r?\n)*)'
)
LIST_ITEM = re.compile(rb"(?m)^[ \t]*item[ \t]*=")


def block_bounds(view, key, start, end, indent=b"", *, required=True):
    opening = indent + key + rb"[ \t]*=[ \t]*\{"
    match = re.compile(opening).match(view, 0, end) if start == 0 else None
    if not match:
        # A literal newline prefix lets the regex engine skip directly to line starts.
        match = re.compile(rb"\n" + opening).search(view, max(0, start - 1), end)
    if not match:
        if required:
            raise SaveFormatError(f"Missing {key.decode()} block")
        return None
    # Empty objects may be written on a single line.
    if re.compile(rb"[ \t]*\}").match(view, match.end(), end):
        return match.end(), match.end()
    if not indent:
        # Some nested databases emit their record braces at column zero.
        next_section = TOP_LEVEL.search(view, match.end(), end)
        return match.end(), next_section.start() + 1 if next_section else end
    closing = re.compile(rb"\n" + indent + rb"(?:\}[ \t]*)+\r?(?=\n|$)")
    close = closing.search(view, match.end(), end)
    if not close:
        raise SaveFormatError(f"Unclosed {key.decode()} block")
    return match.end(), close.start() + 1


def records(view, section, database):
    start, end = block_bounds(view, section, 0, len(view))
    header = re.compile(rb"(?m)^([ \t]+)" + database + rb"[ \t]*=[ \t]*\{")
    found = header.search(view, start, end)
    if not found:
        raise SaveFormatError(f"Missing {section.decode()}.{database.decode()} database")
    # Native market and country records start at column zero inside their
    # database. Melted saves indent those records like ordinary objects.
    first = RECORD.search(view, found.end(), end)
    # Destroyed entries may leave empty slots before the first live record.
    if not first or not DATABASE_PREFIX.fullmatch(view, found.end(), first.start()):
        return
    indent = first.group(1)
    if len(indent) > len(found.group(1)):
        _, end = block_bounds(view, database, start, end, found.group(1))
    pattern = re.compile(rb"\n" + indent + rb"(\d+)[ \t]*=[ \t]*\{[ \t]*\r?(?=\n|$)")
    previous = None
    for match in pattern.finditer(view, first.start() - 1, end):
        if previous is not None:
            yield int(previous.group(1)), previous.end(), match.start() + 1, indent
        previous = match
    if previous is not None:
        yield int(previous.group(1)), previous.end(), end, indent


def numeric_variables(view, start, end, pattern=VARIABLE):
    return {
        match.group(2).decode(): decode_jomini_fixed_point(int(match.group(3) or 0))
        for match in pattern.finditer(view, start, end)
    }


def field_indent(view, start, end, indent):
    first = re.compile(rb"(?m)^" + indent + rb"([ \t]+)\S").search(view, start, end)
    return indent + first.group(1) if first else None


def scoped_variables(view, section, database, pattern=VARIABLE):
    for entity_id, start, end, indent in records(view, section, database):
        fields = field_indent(view, start, end, indent)
        if fields is None:
            continue
        bounds = block_bounds(view, b"variables", start, end, fields, required=False)
        if bounds:
            variables = numeric_variables(view, *bounds, pattern)
            if variables:
                yield entity_id, variables


def metadata(view):
    start, end = block_bounds(view, b"metadata", 0, len(view))
    date = re.compile(rb'(?m)^[ \t]+date[ \t]*=[ \t]*"?(\d+\.\d+\.\d+)"?')
    found = date.search(view, start, end)
    if not found:
        raise SaveFormatError("Missing metadata date")
    compatibility = re.compile(rb"(?m)^([ \t]+)compatibility[ \t]*=[ \t]*\{")
    compatibility_start = compatibility.search(view, start, end)
    names = {}
    if compatibility_start:
        locations = re.compile(rb"(?m)^[ \t]+locations[ \t]*=[ \t]*\{([^{}]*)\}")
        table = locations.search(view, compatibility_start.end(), end)
        if table:
            labels = re.findall(rb'"([^"]*)"|([^\s"]+)', table.group(1))
            names = {i: (quoted or plain).decode("utf-8")
                     for i, (quoted, plain) in enumerate(labels, start=1)}
    return found.group(1).decode(), names


def country_tags(view):
    start, end = block_bounds(view, b"countries", 0, len(view))
    tags = re.compile(rb"(?m)^([ \t]+)tags[ \t]*=[ \t]*\{")
    found = tags.search(view, start, end)
    if not found:
        return {}
    start, end = block_bounds(view, b"tags", start, end, found.group(1))
    tag = re.compile(rb'(?m)^[ \t]+(\d+)[ \t]*=[ \t]*"?([A-Za-z0-9_]+)"?')
    return {int(match.group(1)): match.group(2).decode()
            for match in tag.finditer(view, start, end)}


def market_records(view):
    for market_id, start, end, indent in records(view, b"market_manager", b"database"):
        fields = field_indent(view, start, end, indent)
        if fields is None:
            continue
        center = re.compile(rb"(?m)^" + fields + rb"center[ \t]*=[ \t]*(\d+)\b")
        match = center.search(view, start, end)
        yield market_id, int(match.group(1)) if match else None, start, end, fields


def market_centers(view):
    for _, center_id, *_ in market_records(view):
        if center_id is not None:
            yield center_id


def market_good_values(view, start, end):
    """Read direct fields and Pops from this good's two trade breakdowns."""
    values = {"price": None, "supply": 0.0, "demand": 0.0, "pop_demand": 0.0, "pop_taken": 0.0}
    depth = 0
    pop_metric = None
    for token in MARKET_GOOD_TOKEN.finditer(view, start, end):
        brace, breakdown, field, number = token.groups()
        if brace == b"}":
            if depth == 0:
                break
            depth -= 1
            if depth == 0:
                pop_metric = None
        elif brace == b"{" or breakdown:
            if depth == 0 and breakdown:
                pop_metric = "pop_demand" if breakdown == b"demanded" else "pop_taken"
            depth += 1
        elif field == b"Pops" and depth == 1 and pop_metric:
            values[pop_metric] = float(number)
        elif field and field != b"Pops" and depth == 0:
            values[field.decode()] = float(number)
    return values


def market_goods(view, start, end, fields):
    bounds = block_bounds(view, b"goods", start, end, fields, required=False)
    if not bounds:
        return
    start, end = bounds
    indent = field_indent(view, start, end, fields)
    if indent is None:
        return
    good_block = re.compile(rb"(?m)^" + indent + rb"(" + COUPLED_GOOD_PATTERN + rb")[ \t]*=[ \t]*\{")
    for match in good_block.finditer(view, start, end):
        yield match.group(1).decode(), market_good_values(view, match.end(), end)


def present_values(rows, key):
    return [row[key] for row in rows if row.get(key) is not None]


def country_coupling(countries, good):
    multiplier = f"sol_sub_multiplier_{good}"
    effective = f"sol_good_effective_{good}"
    multipliers = present_values(countries, multiplier)
    effective_values = present_values(countries, effective)
    summary = {
        "countries_with_multiplier": len(multipliers),
        "gt_1": sum(value > 1 for value in multipliers),
        "lt_1": sum(value < 1 for value in multipliers),
        "mean_multiplier": mean(multipliers) if multipliers else None,
        "median_multiplier": median(multipliers) if multipliers else None,
        "max_multiplier": max(multipliers, default=None),
        "mean_effective": mean(effective_values) if effective_values else None,
        "max_effective": max(effective_values, default=None),
    }
    if good in GOODS:
        cohorts = {name: [] for name in ("active_wave", *OUTCOME_COHORTS.values(), "cold_neutral")}
        outcome_key = f"sol_obs_outcome_{good}"
        hot_key = f"sol_obs_hot20_{good}"
        for variables in countries:
            if multiplier not in variables:
                continue
            if variables.get(hot_key, 0) > 0:
                cohorts["active_wave"].append(variables)
            elif outcome_key not in variables:
                cohorts["cold_neutral"].append(variables)
            elif variables[outcome_key] in OUTCOME_COHORTS:
                cohorts[OUTCOME_COHORTS[variables[outcome_key]]].append(variables)
        summary["cohorts"] = {}
        for name, members in cohorts.items():
            multipliers = present_values(members, multiplier)
            effective_values = present_values(members, effective)
            summary["cohorts"][name] = {
                "count": len(members),
                "mean_multiplier": mean(multipliers) if multipliers else None,
                "median_multiplier": median(multipliers) if multipliers else None,
                "mean_effective": mean(effective_values) if effective_values else None,
            }
    return summary


def market_coupling(markets, good):
    supplied = [row for row in markets if row["supply"] > 0]
    prices = present_values(markets, "price")
    supplied_prices = present_values(supplied, "price")
    summary = {
        "markets_seen": len(markets),
        "markets_with_supply": len(supplied),
        "markets_with_pop_demand": sum(row["pop_demand"] > 0 for row in markets),
        "total_supply": fsum(row["supply"] for row in markets),
        "total_demand": fsum(row["demand"] for row in markets),
        "total_pop_demand": fsum(row["pop_demand"] for row in markets),
        "total_pop_taken": fsum(row["pop_taken"] for row in markets),
        "mean_price_all": mean(prices) if prices else None,
        "mean_price_supplied": mean(supplied_prices) if supplied_prices else None,
    }
    ranked = sorted(markets, key=lambda row: (-row["pop_demand"], row["market_id"]))
    summary["top_pop_demand_markets"] = [
        {key: value for key, value in row.items() if key not in ("demand", "mkt_contact")}
        for row in ranked[:10]
    ]
    if good in GOODS:
        hot, cold = [], []
        for row in markets:
            if row["supply"] > 0 or row["demand"] > 0 or row["pop_demand"] > 0:
                (hot if row["mkt_contact"] >= 20 else cold).append(row)
        for name, cohort in (("hot_markets", hot), ("cold_markets", cold)):
            prices = present_values(cohort, "price")
            summary[name] = {
                "count": len(cohort),
                "mean_price": mean(prices) if prices else None,
                "total_pop_demand": fsum(row["pop_demand"] for row in cohort),
                "total_pop_taken": fsum(row["pop_taken"] for row in cohort),
            }
    return summary


def summarize(view):
    date, names = metadata(view)
    bounds = block_bounds(view, b"variables", 0, len(view), required=False)
    globals_found = numeric_variables(view, *bounds) if bounds else {}
    sizes = dict.fromkeys(GOODS, 0)
    if bounds:
        for match in ACTIVE_LIST.finditer(view, *bounds):
            sizes[match.group(2).decode()] = len(LIST_ITEM.findall(match.group(3)))
    globals_summary = {key: globals_found.get(key) for key in GLOBALS}
    globals_summary.update({f"sol_obs_active_{good}": sizes[good] for good in GOODS})

    locations = dict(scoped_variables(view, b"locations", b"locations"))
    markets = []
    goods_by_market = {good: [] for good in COUPLED_AND_PEER_GOODS}
    for market_id, center_id, start, end, fields in market_records(view):
        center_values = locations.get(center_id, {})
        if center_id is not None:
            markets.append(center_values)
        for good, values in market_goods(view, start, end, fields):
            row = {"market_id": market_id, "center_id": center_id,
                   "center_name": names.get(center_id), **values}
            if good in GOODS:
                row["mkt_x"] = center_values.get(f"sol_obs_mkt_x_{good}")
                row["mkt_contact"] = center_values.get(f"sol_obs_mkt_contact_{good}", 0)
            goods_by_market[good].append(row)
    countries = dict(scoped_variables(view, b"countries", b"database", COUNTRY_VARIABLE))
    tags = country_tags(view)

    location_summary, market_summary, checks, top_countries, outcomes = {}, {}, {}, {}, {}
    for good in GOODS:
        heat, fatigue = f"sol_obs_x_{good}", f"sol_obs_f_{good}"
        readings = [(i, values.get(heat, 0), values.get(fatigue, 0))
                    for i, values in locations.items()]
        hottest = sorted((row for row in readings if row[1] > 0),
                         key=lambda row: (-row[1], row[0]))
        location_summary[good] = {
            "x_gt_0": len(hottest),
            "x_gte_20": sum(x >= 20 for _, x, _ in hottest),
            "x_gte_45": sum(x >= 45 for _, x, _ in hottest),
            "f_gt_0": sum(f > 0 for _, _, f in readings),
            "f_gte_100": sum(f >= 100 for _, _, f in readings),
            "top_locations": [
                {"location_id": i, "name": names.get(i), "x": x, "f": f}
                for i, x, f in hottest[:15]
            ],
        }
        origin = f"sol_obs_mkt_origin_{good}"
        contact = f"sol_obs_mkt_contact_{good}"
        market_heat = f"sol_obs_mkt_x_{good}"
        market_summary[good] = {
            "origin_eq_1": sum(values.get(origin, 0) == 1 for values in markets),
            "contact_gte_20": sum(values.get(contact, 0) >= 20 for values in markets),
            "x_gt_0": sum(values.get(market_heat, 0) > 0 for values in markets),
        }
        hot20 = f"sol_obs_hot20_{good}"
        ranking = sorted(((i, values[hot20]) for i, values in countries.items()
                          if values.get(hot20, 0) > 0),
                         key=lambda row: (-row[1], row[0]))
        top_countries[good] = [
            {"country_id": i, "tag": tags.get(i), "hot20": n,
             **{field: countries[i].get(f"{variable}_{good}")
                for field, variable in TOP_COUNTRY_FIELDS.items()}}
            for i, n in ranking[:15]
        ]
        outcome_key = f"sol_obs_outcome_{good}"
        wave_seen_key = f"sol_obs_wave_seen_{good}"
        outcomes[good] = {
            "wave_seen": sum(v.get(wave_seen_key) == 1 for v in countries.values()),
            **{name: sum(v.get(outcome_key) == value for v in countries.values())
               for value, name in OUTCOMES.items()},
        }
        checks[good] = {
            "active_list_size": sizes[good],
            "locations_x_gt_0": len(hottest),
            "matches": sizes[good] == len(hottest),
        }

    return {
        "date": date,
        "globals": globals_summary,
        "locations": location_summary,
        "markets": market_summary,
        "countries": {
            "coffee_incumbents": sum(v.get("sol_obs_incumbent") == 1 for v in countries.values()),
            "tea_incumbents": sum(v.get("sol_obs_incumbent") == 2 for v in countries.values()),
            "tea_pivots_done": sum(v.get("sol_obs_tea_pivot_done") == 1 for v in countries.values()),
            "top_countries": top_countries,
            "outcomes": outcomes,
        },
        "consistency": checks,
        "coupling": {
            "countries": {good: country_coupling(countries.values(), good)
                          for good in COUPLED_AND_PEER_GOODS},
            "markets": {good: market_coupling(goods_by_market[good], good)
                        for good in COUPLED_AND_PEER_GOODS},
        },
    }


def extract_save(path):
    with Path(path).open("rb") as stream:
        header = stream.read(256)
        if not header.startswith(SAVE_HEADER):
            raise SaveFormatError("Expected an EU5 save beginning with SAV")
        if re.match(rb"SAV[^\r\n]*\r?\nmetadata[ \t]*=", header):
            # Packed saves can expose plaintext metadata before the ZIP body.
            with mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as view:
                if view.find(b"\nlocations") >= 0 and view.find(b"\x00") < 0:
                    return summarize(view)

    rakaly = shutil.which("rakaly")
    if rakaly is None:
        raise SaveFormatError("Packed EU5 saves require an EU5-capable Rakaly CLI on PATH")
    with tempfile.TemporaryFile() as plaintext:
        result = subprocess.run(
            [rakaly, "melt", "--to-stdout", str(Path(path).resolve())],
            stdout=plaintext, stderr=subprocess.PIPE, check=False,
        )
        if result.returncode or plaintext.seek(0, 2) == 0:
            raise SaveFormatError(f"Rakaly failed to decode the EU5 save (exit {result.returncode})")
        with mmap.mmap(plaintext.fileno(), 0, access=mmap.ACCESS_READ) as view:
            return summarize(view)


def csv_rows(summary):
    """Flatten the report into scope/good/entity/metric rows."""
    for metric, value in summary["globals"].items():
        yield ("global", "", "", "", metric, value)
    for good in GOODS:
        for metric, value in summary["locations"][good].items():
            if metric == "top_locations":
                for row in value:
                    for name in ("x", "f"):
                        yield ("location", good, row["location_id"], row["name"], name, row[name])
            else:
                yield ("locations", good, "", "", metric, value)
        for metric, value in summary["markets"][good].items():
            yield ("markets", good, "", "", metric, value)
        for metric, value in summary["consistency"][good].items():
            yield ("consistency", good, "", "", metric, value)
        for row in summary["countries"]["top_countries"][good]:
            yield ("country", good, row["country_id"], row["tag"], "hot20", row["hot20"])
    for metric, value in summary["countries"].items():
        if metric not in ("top_countries", "outcomes"):
            yield ("countries", "", "", "", metric, value)

    for good, outcomes in summary["countries"].get("outcomes", {}).items():
        for metric, value in outcomes.items():
            yield ("country_outcomes", good, "", "", metric, value)
        for row in summary["countries"]["top_countries"][good]:
            for metric in TOP_COUNTRY_FIELDS:
                yield ("coupling_country", good, row["country_id"], row["tag"], metric, row[metric])

    coupling = summary.get("coupling", {})
    for good, metrics in coupling.get("countries", {}).items():
        for metric, value in metrics.items():
            if metric == "cohorts":
                for name, cohort in value.items():
                    for cohort_metric, reading in cohort.items():
                        yield ("coupling_country_cohort", good, "", name, cohort_metric, reading)
            else:
                yield ("coupling_countries", good, "", "", metric, value)
    for good, metrics in coupling.get("markets", {}).items():
        for metric, value in metrics.items():
            if metric == "top_pop_demand_markets":
                for row in value:
                    for name, reading in row.items():
                        if name not in ("market_id", "center_name"):
                            yield ("coupling_market", good, row["market_id"], row["center_name"], name, reading)
            elif metric in ("hot_markets", "cold_markets"):
                for name, reading in value.items():
                    yield ("coupling_market_cohort", good, "", metric, name, reading)
            else:
                yield ("coupling_markets", good, "", "", metric, value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save", type=Path)
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--out-csv", type=Path)
    args = parser.parse_args(argv)

    try:
        outputs = [path for path in (args.out_json, args.out_csv) if path is not None]
        for path in outputs:
            if (path.suffix.lower() == ".eu5" or path.resolve().suffix.lower() == ".eu5"
                    or (path.exists() and path.samefile(args.save))):
                raise ValueError("Output paths must be separate from EU5 saves")
        if len(outputs) == 2 and (
            outputs[0].resolve() == outputs[1].resolve()
            or (all(path.exists() for path in outputs) and outputs[0].samefile(outputs[1]))
        ):
            raise ValueError("JSON and CSV output paths must be different")
        summary = extract_save(args.save)
        output = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False)
        if args.out_json:
            args.out_json.write_text(output + "\n", encoding="utf-8")
        if args.out_csv:
            with args.out_csv.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(("date", "scope", "good", "entity_id", "name", "metric", "value"))
                writer.writerows((summary["date"], *row) for row in csv_rows(summary))
        print(output)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
