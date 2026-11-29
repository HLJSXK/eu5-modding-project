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
        lines = [f"flag=sol_obs_{key}", "data={", "\ttype=value"]
        if value is not None:
            lines.append(f"\tidentity={value}")
        entries.append("\n".join(lines + ["}"]))
    return "data={ {\n" + "\n} {\n".join(entries) + "\n} }\n"


def database(section, database_key, records, *, nested, first=""):
    padding = "\t\t" if nested else ""
    body = "\n".join(f"{i}={{\n{indent(fields, chr(9))}\n}}" for i, fields in records)
    return f"{section}={{\n{first}\t{database_key}={{\n{indent(body, padding)}\n\t}}\n}}\n"


def obs_fields(**values):
    return "variables={\n" + indent(variables(values), "\t") + "}"


def fixture_save(*, melted=False):
    metadata = (
        "SAV03005096b5360004e88d00000000\nmetadata={\n\tdate=1339.1.14\n"
        '\tcompatibility={\n\t\tlocations={ "茶港" dune plain }\n\t}\n}\n'
    )
    global_variables = variables({"initialized": 100000, "month": 2100000,
                                  "coffee_origin_month": 148300000,
                                  "tea_pivot_total": None})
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
    assert summary["countries"] == {
        "coffee_incumbents": 1, "tea_incumbents": 1, "tea_pivots_done": 1,
        "top_countries": {
            "coffee": [{"country_id": 41, "tag": "EXA", "hot20": 3}],
            "tea": [{"country_id": 41, "tag": "EXA", "hot20": 5},
                    {"country_id": 42, "tag": "ANO", "hot20": 5}],
            "tobacco": [],
        },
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
