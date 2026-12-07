"""Exercise the observer CLI against synthetic EU5 saves."""

import csv
import json
import sys
from textwrap import indent

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

import extract_obsession_save as observer


def variables(values):
    entries = []
    for key, value in values.items():
        lines = [f"flag={key}", "data={", "\ttype=value"]
        if value is not None:
            lines.append(f"\tidentity={value}")
        entries.append("\n".join(lines + ["}"]))
    return "data={ {\n" + "\n} {\n".join(entries) + "\n} }\n"


def database(section, database_key, records, *, nested, first=""):
    padding = "\t\t" if nested else ""
    body = "\n".join(f"{i}={{\n{indent(fields, chr(9))}\n}}" for i, fields in records)
    return f"{section}={{\n{first}\t{database_key}={{\n{indent(body, padding)}\n\t}}\n}}\n"


def obs_fields(**values):
    return variable_fields({f"sol_obs_{key}": value for key, value in values.items()})


def variable_fields(values):
    return "variables={\n" + indent(variables(values), "\t") + "}"


def fixture_save(*, melted=False):
    metadata = (
        "SAV03005096b5360004e88d00000000\nmetadata={\n\tdate=1339.1.14\n"
        '\tcompatibility={\n\t\tlocations={ "茶港" dune plain }\n\t}\n}\n'
    )
    global_variables = variables({"sol_obs_initialized": 100000, "sol_obs_month": 2100000,
                                  "sol_obs_coffee_origin_month": 148300000,
                                  "sol_obs_tea_pivot_total": None})
    globals_block = (
        "variables={\n" + indent(global_variables, "\t")
        + '\tlist={ {\n\t\t\tname="sol_obs_active_tea"\n'
        "\t\t\titem={\n\t\t\t\ttype=loc\n\t\t\t\tlocation=1\n\t\t\t}\n"
        '\t\t\tduration={ 1 }\n\t\t} {\n\t\t\tname=unrelated\n'
        "\t\t\titem={ type=loc location=2 }\n\t\t} }\n}\n"
    )
    locations = database("locations", "locations", [
        (1, obs_fields(x_tea=4500000, f_tea=10000000, mkt_origin_tea=100000,
                       mkt_contact_tea=2000000, mkt_x_tea=100000)),
        (2, obs_fields(x_tea=2000000, f_tea=9999999, mkt_origin_tea=100000,
                       mkt_contact_tea=2000000, mkt_x_tea=100000)),
        (3, obs_fields(x_tea=None, f_tea=(1 << 64) - 1, x_tobacco=1)),
    ], nested=True)
    markets = database("market_manager", "database", [
        (0, "center=1"), (53, "center=3"),
    ], nested=melted)
    countries = database("countries", "database", [
        (41, 'country_name="Example"\n' + obs_fields(
            incumbent=100000, hot20_tea=500000, hot20_coffee=300000)),
        (42, 'country_name="Another"\n' + obs_fields(
            incumbent=200000, tea_pivot_done=100000, hot20_tea=500000)),
        (43, 'country_name="Third"\n' + obs_fields(tea_pivot_done=200000)),
    ], nested=melted, first="\ttags={\n\t\t41=EXA\n\t\t42=ANO\n\t}\n")
    return metadata + globals_block + countries + markets + locations


@pytest.mark.parametrize("melted", [False, True])
def test_extracts_scope_counts_thresholds_and_rankings(tmp_path, melted):
    path = tmp_path / "observer.txt"
    path.write_bytes(fixture_save(melted=melted).replace("\n", "\r\n").encode())
    summary = observer.extract_save(path)
    assert summary["date"] == "1339.1.14"
    assert summary["globals"] == {
        "sol_obs_initialized": 1, "sol_obs_month": 21, "sol_obs_coffee_origin_month": 1483,
        "sol_obs_tea_pivot_total": 0, "sol_obs_active_coffee": 0, "sol_obs_active_tea": 1,
        "sol_obs_active_tobacco": 0,
    }
    assert summary["locations"]["tea"] == {
        "x_gt_0": 2, "x_gte_20": 2, "x_gte_45": 1, "f_gt_0": 2, "f_gte_100": 1,
        "top_locations": [
            {"location_id": 1, "name": "茶港", "x": 45, "f": 100},
            {"location_id": 2, "name": "dune", "x": 20, "f": 99.99999},
        ],
    }
    assert summary["locations"]["tobacco"]["top_locations"] == [
        {"location_id": 3, "name": "plain", "x": 0.00001, "f": 0},
    ]
    assert summary["markets"]["tea"] == {"origin_eq_1": 1, "contact_gte_20": 1, "x_gt_0": 1}
    absent = dict.fromkeys(("outcome", "sub_multiplier", "sub_size", "good_effective"))
    assert summary["countries"] == {
        "coffee_incumbents": 1, "tea_incumbents": 1, "tea_pivots_done": 1,
        "top_countries": {
            "coffee": [{"country_id": 41, "tag": "EXA", "hot20": 3, **absent}],
            "tea": [{"country_id": 41, "tag": "EXA", "hot20": 5, **absent},
                    {"country_id": 42, "tag": "ANO", "hot20": 5, **absent}],
            "tobacco": [],
        },
        "outcomes": {good: {"wave_seen": 0, "reject": 0, "tradition": 0, "obsession": 0}
                     for good in ("coffee", "tea", "tobacco")},
    }
    assert summary["consistency"]["tea"] == {
        "active_list_size": 1, "locations_x_gt_0": 2, "matches": False,
    }
    assert summary["consistency"]["coffee"]["matches"] is True


@pytest.mark.parametrize("padding", ["", "\t\t"])
def test_market_centers_skip_leading_empty_database_slots(padding):
    markets = database("market_manager", "database", [
        (1, "center=10"), (5, "center=20"),
    ], nested=bool(padding))
    markets = markets.replace(
        "\tdatabase={\n", f"\tdatabase={{\n{padding}0=none\n{padding}2 = none\n",
    )
    assert list(observer.market_centers(markets.replace("\n", "\r\n").encode())) == [10, 20]


def test_country_coupling_and_outcomes():
    peers = ("wine", "cocoa", "beer", "liquor")
    peer_values = {f"{key}_{good}": value for good in peers for key, value in (
        ("sol_sub_multiplier", 75000), ("sol_sub_size", 300000), ("sol_good_effective", 225000),
    )}
    rows = [
        (1, dict(sol_obs_hot20_coffee=200000, sol_obs_wave_seen_coffee=100000,
                 sol_obs_outcome_coffee=100000, sol_sub_multiplier_coffee=200000,
                 sol_sub_size_coffee=400000, sol_good_effective_coffee=800000)),
        (2, dict(sol_obs_hot20_coffee=100000, sol_sub_multiplier_coffee=140000)),
        (3, dict(sol_obs_outcome_coffee=100000, sol_sub_multiplier_coffee=160000,
                 sol_good_effective_coffee=640000)),
        (4, dict(sol_obs_outcome_coffee=None, sol_obs_wave_seen_coffee=100000,
                 sol_sub_multiplier_coffee=100000, sol_good_effective_coffee=400000)),
        (5, dict(sol_obs_hot20_coffee=-100000, sol_obs_outcome_coffee=(1 << 64) - 100000,
                 sol_sub_multiplier_coffee=50000, sol_good_effective_coffee=200000)),
        (6, dict(sol_obs_wave_seen_coffee=200000, sol_sub_multiplier_coffee=100000,
                 sol_good_effective_coffee=0, sol_sub_multiplier_coffee_extra=900000,
                 sol_sub_multiplier_elephants=900000, **peer_values)),
        (7, dict(sol_obs_outcome_coffee=-100000, sol_obs_wave_seen_tea=100000,
                 sol_obs_outcome_tea=None, sol_obs_outcome_tobacco=100000,
                 sol_good_effective_coffee=100000)),
    ]
    countries = database("countries", "database", [(i, variable_fields(v)) for i, v in rows],
                         nested=True, first="\ttags={\n\t\t1=ONE\n\t}\n")
    empty = "market_manager={\n\tdatabase={}\n}\nlocations={\n\tlocations={}\n}\n"
    source = ("SAV\nmetadata={\n\tdate=1400.1.1\n}\n" + countries + empty).encode()
    summary = observer.summarize(source)
    assert summary["countries"]["outcomes"] == {
        "coffee": {"wave_seen": 2, "reject": 2, "tradition": 1, "obsession": 2},
        "tea": {"wave_seen": 1, "reject": 0, "tradition": 1, "obsession": 0},
        "tobacco": {"wave_seen": 0, "reject": 0, "tradition": 0, "obsession": 1},
    }
    assert summary["countries"]["top_countries"]["coffee"] == [
        {"country_id": 1, "tag": "ONE", "hot20": 2, "outcome": 1, "sub_multiplier": 2,
         "sub_size": 4, "good_effective": 8},
        {"country_id": 2, "tag": None, "hot20": 1, "outcome": None, "sub_multiplier": 1.4,
         "sub_size": None, "good_effective": None},
    ]
    coupling = summary["coupling"]["countries"]
    assert list(coupling) == ["coffee", "tea", "tobacco", *peers]
    coffee = coupling["coffee"]
    assert {key: value for key, value in coffee.items() if key != "cohorts"} == {
        "countries_with_multiplier": 6, "gt_1": 3, "lt_1": 1,
        "mean_multiplier": pytest.approx(1.25), "median_multiplier": 1.2, "max_multiplier": 2,
        "mean_effective": pytest.approx(21.4 / 6), "max_effective": 8,
    }
    assert coffee["cohorts"] == {
        name: {"count": count, "mean_multiplier": mult, "median_multiplier": mult,
               "mean_effective": effective}
        for name, count, mult, effective in (
            ("active_wave", 2, 1.7, 8), ("outcome_obsession", 1, 1.6, 6.4),
            ("outcome_tradition", 1, 1, 4), ("outcome_reject", 1, 0.5, 2),
            ("cold_neutral", 1, 1, 0),
        )
    }
    assert coupling["tea"]["cohorts"]["outcome_tradition"] == {
        "count": 0, "mean_multiplier": None, "median_multiplier": None, "mean_effective": None,
    }
    for good in peers:
        assert coupling[good] == {
            "countries_with_multiplier": 1, "gt_1": 0, "lt_1": 1,
            "mean_multiplier": 0.75, "median_multiplier": 0.75, "max_multiplier": 0.75,
            "mean_effective": 2.25, "max_effective": 2.25,
        }
    parsed = dict(observer.scoped_variables(source, b"countries", b"database", observer.COUNTRY_VARIABLE))
    assert {k for k in parsed[6] if k.startswith("sol_sub_multiplier_")} == {
        "sol_sub_multiplier_coffee", *(f"sol_sub_multiplier_{good}" for good in peers),
    }
    assert all(parsed[6][f"sol_sub_size_{good}"] == 3 for good in peers)
    csv = list(observer.csv_rows(summary))
    assert ("country", "coffee", 1, "ONE", "hot20", 2.0) in csv
    assert ("coupling_country", "coffee", 1, "ONE", "sub_size", 4.0) in csv
    assert ("country_outcomes", "coffee", "", "", "tradition", 1) in csv
    assert ("coupling_country_cohort", "coffee", "", "outcome_reject", "mean_multiplier", 0.5) in csv
    assert ("coupling_countries", "beer", "", "", "max_effective", 2.25) in csv


@pytest.mark.parametrize("melted", [False, True])
def test_market_coupling_and_contact_split(melted):
    metadata = 'SAV\nmetadata={\n\tdate=1400.1.1\n\tcompatibility={\n\t\tlocations={ Hot Cold Idle }\n\t}\n}\n'
    locations = database("locations", "locations", [
        (1, obs_fields(mkt_contact_coffee=2000000, mkt_x_coffee=300000)),
        (2, obs_fields(mkt_contact_coffee=1999999, mkt_x_coffee=900000)),
        (3, obs_fields(mkt_contact_coffee=5000000)),
    ], nested=True)
    markets = database("market_manager", "database", [
        (10, 'center=1\nprice=99\ngoods={\n\tcoffee={\n\t\tprice=3.5\n\t\tsupply=10\n\t\tdemand=8\n'
             '\t\tdemanded={\n\t\t\tPops=6\n\t\t\tTrade=2\n\t\t}\n'
             '\t\ttaken={ Pops=5 Building=1 }\n\t\tother={ supply=100 demanded={ Pops=100 } }\n\t}\n'
             '\twine={ price=4.5 demand=2 taken={ Pops=1.5 } demanded={ Pops=2 } }\n'
             '\tgrain={ price=100 supply=100 demanded={ Pops=100 } }\n}'),
        (11, 'center=2\ngoods={\n\tcoffee={ price=2.5 demand=4 demanded={ Pops=3 } }\n}'),
        (12, 'center=3\ngoods={\n\tcoffee={ price=1.5 }\n}'),
        (13, 'center=4\ngoods={\n\tcoffee={ price=4.5 supply=2 }\n}'),
        (14, 'center=4\ngoods={\n\tcoffee={ price=3 demand=1 demanded={ Building=1 } }\n}'),
    ], nested=melted)
    countries = "countries={\n\tdatabase={}\n}\n"
    summary = observer.summarize((metadata + markets + countries + locations).replace("\n", "\r\n").encode())
    coupling = summary["coupling"]["markets"]
    assert list(coupling) == ["coffee", "tea", "tobacco", "wine", "cocoa", "beer", "liquor"]
    coffee = coupling["coffee"]
    assert {key: value for key, value in coffee.items() if key != "top_pop_demand_markets"} == {
        "markets_seen": 5, "markets_with_supply": 2, "markets_with_pop_demand": 2,
        "total_supply": 12, "total_demand": 13, "total_pop_demand": 9, "total_pop_taken": 5,
        "mean_price_all": 3, "mean_price_supplied": 4,
        "hot_markets": {"count": 1, "mean_price": 3.5, "total_pop_demand": 6, "total_pop_taken": 5},
        "cold_markets": {"count": 3, "mean_price": pytest.approx(10 / 3),
                         "total_pop_demand": 3, "total_pop_taken": 0},
    }
    ranked = coffee["top_pop_demand_markets"]
    assert [row["market_id"] for row in ranked] == [10, 11, 12, 13, 14]
    assert ranked[:2] == [
        {"market_id": 10, "center_id": 1, "center_name": "Hot", "mkt_x": 3,
         "price": 3.5, "supply": 10, "pop_demand": 6, "pop_taken": 5},
        {"market_id": 11, "center_id": 2, "center_name": "Cold", "mkt_x": 9,
         "price": 2.5, "supply": 0, "pop_demand": 3, "pop_taken": 0},
    ]
    assert ranked[2]["mkt_x"] is None
    assert coupling["wine"] == {
        "markets_seen": 1, "markets_with_supply": 0, "markets_with_pop_demand": 1,
        "total_supply": 0, "total_demand": 2, "total_pop_demand": 2, "total_pop_taken": 1.5,
        "mean_price_all": 4.5, "mean_price_supplied": None,
        "top_pop_demand_markets": [
            {"market_id": 10, "center_id": 1, "center_name": "Hot", "price": 4.5,
             "supply": 0, "pop_demand": 2, "pop_taken": 1.5},
        ],
    }
    assert coupling["liquor"]["mean_price_all"] is None
    rows = list(observer.csv_rows(summary))
    assert ("coupling_markets", "coffee", "", "", "total_demand", 13.0) in rows
    assert ("coupling_market_cohort", "coffee", "", "hot_markets", "total_pop_taken", 5.0) in rows
    assert ("coupling_market", "coffee", 10, "Hot", "pop_demand", 6.0) in rows


def test_cli_writes_summary_and_csv_without_changing_input(tmp_path, capsys):
    save = tmp_path / "observer.txt"
    data = fixture_save().encode()
    save.write_bytes(data)
    json_path, csv_path = tmp_path / "summary.json", tmp_path / "summary.csv"
    observer.main([str(save), "--out-json", str(json_path), "--out-csv", str(csv_path)])
    output = capsys.readouterr().out
    assert json.loads(output) == json.loads(json_path.read_text(encoding="utf-8"))
    with csv_path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert {"date": "1339.1.14", "scope": "location", "good": "tea", "entity_id": "1",
            "name": "茶港", "metric": "x", "value": "45.0"} in rows
    assert save.read_bytes() == data
    with pytest.raises(SystemExit, match="1"):
        observer.main([str(save), "--out-json", str(save)])
    assert save.read_bytes() == data


def test_save_without_obsession_variables(tmp_path):
    path = tmp_path / "vanilla.txt"
    path.write_text(
        "SAV\nmetadata={\n\tdate=1337.4.1\n}\n"
        "countries={\n\tdatabase={}\n}\nmarket_manager={\n\tdatabase={}\n}\n"
        "locations={\n\tlocations={}\n}\n", encoding="utf-8",
    )
    result = observer.extract_save(path)
    assert result["globals"]["sol_obs_initialized"] is None
    assert result["locations"]["tea"]["top_locations"] == []
    assert result["consistency"]["tea"]["matches"] is True


def test_packed_save_requires_decoder_and_reads_its_stdout(tmp_path, monkeypatch):
    path = tmp_path / "packed.bin"
    data = b"SAV\nmetadata={\n}\nPK\x03\x04\x00"
    path.write_bytes(data)
    monkeypatch.setattr(observer.shutil, "which", lambda _: None)
    with pytest.raises(observer.SaveFormatError, match="Rakaly"):
        observer.extract_save(path)

    def melt(args, *, stdout, stderr, check):
        assert args == ["rakaly", "melt", "--to-stdout", str(path)]
        stdout.write(fixture_save(melted=True).encode())
        stdout.flush()
        return observer.subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(observer.shutil, "which", lambda _: "rakaly")
    monkeypatch.setattr(observer.subprocess, "run", melt)
    assert observer.extract_save(path)["markets"]["tea"]["contact_gte_20"] == 1
    assert path.read_bytes() == data
