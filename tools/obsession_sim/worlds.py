"""World state timelines. Rules receive state, never fact dates or place names."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import random

import numpy as np

from .eu5_map import _parse, _pairs, _field


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                                     separators=(",", ":")).encode()).hexdigest()


def snapshot_hash(entry):
    return (canonical_hash({'world':entry['sha256'],'relations':entry['relations_sha256']})
            if entry.get('relations_sha256') else entry['sha256'])


def bindings_key(timeline, seed, omit_wc):
    return canonical_hash([timeline.hash, seed, omit_wc,
                           hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])


def month_of(date, start=1337):
    y, m, *_ = map(int, date.split("."))
    if not 1 <= m <= 12:
        raise ValueError("invalid world snapshot month")
    return (y - start) * 12 + m - 1


def religion_groups(root):
    result = {}
    for path in sorted((Path(root) / "in_game/common/religions").glob("*.txt")):
        for key, body in _pairs(_parse(path)):
            if isinstance(body, list):
                group = _field(body, "group")
                if group:
                    result[key] = group
    return result


class SnapshotSequence:
    """Load an observer snapshot only when its world is actually needed.

    Historical parameter scans need the initial allocation only. Loading every
    late observer world in every worker would waste gigabytes beside the game.
    """
    def __init__(self,path,manifest):
        self.path,self.manifest,self.cache=Path(path),manifest,{}
        self.index = None
        entries=manifest["snapshots"]
        dates=[month_of(e["date"]) for e in entries]
        if not dates or any(a>=b for a,b in zip(dates,dates[1:])):
            raise ValueError("timeline must contain strictly increasing snapshot dates")

    def __len__(self):
        return len(self.manifest["snapshots"])

    def __iter__(self):
        for index in range(len(self)):
            yield self[index]

    def __getitem__(self,index):
        if index<0:
            index+=len(self)
        if index in self.cache:
            return self.cache[index]
        entry=self.manifest["snapshots"][index]
        target = (self.path.parent / entry["file"]).resolve()
        if not target.is_relative_to(self.path.parent.resolve()):
            raise ValueError("snapshot path escapes timeline directory")
        raw = target.read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError("world snapshot hash mismatch: " + entry["file"])
        snap = json.loads(raw)
        if snap.get("format") != "obsession.world-snapshot/2" or snap["metadata"]["date"] != entry["date"]:
            raise ValueError("world snapshot metadata mismatch")
        if snap["metadata"].get("playthrough_id") != self.manifest["id"]:
            raise ValueError("mixed playthroughs in one world")
        if bool(entry.get('relations_file'))!=bool(entry.get('relations_sha256')):
            raise ValueError('incomplete relationship supplement reference')
        if entry.get('relations_file'):
            relation_path=(self.path.parent/entry['relations_file']).resolve()
            if not relation_path.is_relative_to(self.path.parent.resolve()):
                raise ValueError('relationship supplement escapes timeline directory')
            relation_raw=relation_path.read_bytes()
            if hashlib.sha256(relation_raw).hexdigest()!=entry['relations_sha256']:
                raise ValueError('relationship supplement hash mismatch')
            relations=json.loads(relation_raw)
            if (relations.get('format')!='obsession.world-relations/1' or relations.get('date')!=entry['date']
                    or relations.get('playthrough_id')!=self.manifest['id'] or relations.get('world_snapshot_sha256')!=entry['sha256']
                    or relations.get('source_sha256')!=snap.get('source',{}).get('sha256')):
                raise ValueError('relationship source/world/date mismatch')
            links=list(snap.get('links',[]))
            for relation in relations['relations']:
                a,b=relation['first'],relation['second'];kind=relation['kind']
                if kind not in ('marriage','diplomacy') or a not in snap['countries'] or b not in snap['countries']:
                    raise ValueError('invalid relationship endpoints/kind')
                for actor,other in ((a,b),(b,a)):
                    links.append({'kind':kind,'actor':actor,'other':other,'good':None,
                                  'fact_id':f'O:{kind}:{a}:{b}'})
            snap['links']=links
        snap["_snapshot_sha256"] = snapshot_hash(entry)
        self.cache[index]=snap
        while len(self.cache)>2:
            del self.cache[next(iter(self.cache))]
        return snap

    def summary(self):
        """Retain small identifier indexes, rather than every population dict."""
        if self.index is None:
            countries,markets,faiths=set(),set(),{}
            for snapshot in self:
                countries.update(snapshot['countries'])
                countries.update(loc['owner'] for loc in snapshot['locations'].values() if loc.get('owner'))
                markets.update(snapshot['markets'])
                faiths.update(snapshot.get('religion_groups',{}))
            self.index=(sorted(countries),sorted(markets),faiths)
        return self.index


def read_timeline(path,*,lazy=False):
    path=Path(path)
    manifest=json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("format") != "obsession.world-timeline/1":
        raise ValueError("unsupported world timeline")
    sequence=SnapshotSequence(path,manifest)
    return manifest,sequence if lazy else list(sequence)


def historical_base(graph, observed_initial, reference_root):
    """1337 ownership, capitals, populations and faiths from engine setup.

    Market boundaries use the earliest observed engine allocation, a declared
    near-start approximation. Foreign residency comes ONLY from cited facts.
    """
    root = Path(reference_root)
    setup = root / "main_menu/setup/1337"
    result = deepcopy(observed_initial)
    result["metadata"] = {"date": "1337.1.1", "playthrough_id": "R"}
    result["source"] = {"kind": "engine 1337 setup", "market_boundary_proxy": observed_initial["metadata"]["date"],
                         "reference_root": str(root), "grade": "W-C", "market_only": True}
    countries = _field(_field(_parse(setup / "10_countries.txt"), "countries", []), "countries", [])
    definitions={}
    for path in sorted((root/'in_game/setup/countries').glob('*.txt')):
        for tag,body in _pairs(_parse(path)):
            if isinstance(body,list):
                definitions[tag]={'culture':_field(body,'culture_definition'),'religion':_field(body,'religion_definition')}
    result["countries"] = {tag: {"tag": tag, "capital": _field(body, "capital"),
                                  "culture": _field(body, "culture") or definitions.get(tag,{}).get('culture'),
                                  "religion": _field(body, "religion") or definitions.get(tag,{}).get('religion')}
                           for tag, body in _pairs(countries) if isinstance(body, list)}
    for path in sorted((root / "in_game/common/religions").glob("*.txt")):
        for faith, body in _pairs(_parse(path)):
            if isinstance(body, list) and _field(body, "has_religious_head") == "yes":
                leader = _field(body, "important_country")
                if leader in result["countries"]:
                    result["countries"][leader].setdefault("religious_leader_for", []).append(faith)
    pops = _field(_parse(setup / "06_pops.txt"), "locations", [])
    population = {}
    for name, body in _pairs(pops):
        if isinstance(body, list):
            population[name] = sum(float(_field(pop, "size", 0)) for key, pop in _pairs(body)
                                   if key == "define_pop" and isinstance(pop, list))
    static_columns = {key:graph.attrs.get(key) or [None]*graph.n for key in ("culture","religion","raw_material")}
    for v, name in enumerate(graph.names):
        loc = result["locations"][name]
        loc["owner"] = graph.group_names[graph.owner[v]] if graph.owner[v] >= 0 else None
        loc["population"] = population.get(name, 0.)
        for key in ("culture", "religion", "raw_material"):
            loc[key] = static_columns[key][v]
    result["roads"] = [[a, b, "gravel_road"] for a, b in _pairs(
        _field(_parse(setup / "09_roads.txt"), "road_network", [])) if isinstance(b, str)]
    for rec in result["markets"].values():
        rec["merchants"] = {}
        rec.pop("domestic", None)
    result["links"], result["facts_active"] = [], []
    result.pop("_snapshot_sha256", None)
    result["_snapshot_sha256"] = canonical_hash(result)
    return result


def sample_facts(facts, seed, omit_wc=False):
    out = []
    ids = set()
    for row in facts:
        required = {"id", "fact", "start", "end", "grade", "source", "goods", "kind"}
        if not required <= row.keys():
            raise ValueError("incomplete world fact: " + str(row.get("id")))
        if row["id"] in ids:
            raise ValueError("duplicate world fact id: " + row["id"])
        ids.add(row["id"])
        if row["kind"] not in ("formation", "ownership", "ownership_region", "capital", "state_religion",
                                "residency", "marriage", "diplomacy", "diplomacy_network", "reform", "ban", "ceremony"):
            raise ValueError("unsupported world fact kind: " + row["kind"])
        if row["goods"] != "all" and not isinstance(row["goods"], list):
            raise ValueError("world fact goods must be 'all' or an explicit list")
        actors = [k for k in ("actor_location", "actor_tag", "actor_country") if k in row]
        if (row["kind"] not in ("diplomacy_network", "formation") and len(actors) != 1) or len(actors) > 1:
            raise ValueError("world fact needs exactly one actor: " + row["id"])
        if row["grade"] not in ("W-A", "W-B", "W-C"):
            raise ValueError("invalid fact evidence grade")
        if omit_wc and row["grade"] == "W-C":
            continue
        rec = deepcopy(row)
        # Keyed streams keep the other facts unchanged during ablations.
        rng = random.Random(canonical_hash([seed, "world", row["id"]]))
        for key in ("start", "end"):
            value = row[key]
            if isinstance(value, list):
                if len(value) != 2 or value[1] < value[0]:
                    raise ValueError("invalid world fact interval")
                value = rng.uniform(*value)
            rec[key + "_month"] = round((value - 1337) * 12)
        if rec["start_month"] >= rec["end_month"]:
            raise ValueError("world fact ends before it starts: " + row["id"])
        out.append(rec)
    return out


@dataclass
class WorldState:
    owner: np.ndarray
    population: np.ndarray
    market: np.ndarray
    capitals: dict
    countries: dict
    markets: list
    roads: dict
    culture: list
    religion: list
    religion_group: list
    raw_material: list
    links: list
    facts_active: list
    snapshot_date: str
    territory_by_market: list | None = None
    fact_effects: dict | None = None
    regional_merchants: dict | None = None


class Timeline:
    def __init__(self, graph, snapshots, *, kind="O", world_id=None, facts=(), seed=0, faith_groups=None, omit_wc=False,
                 residency_power=1., merchant_archive=None):
        self.graph = graph
        self.kind = kind
        self.residency_power = residency_power
        self.snapshots = snapshots
        self.id = world_id or ("R" if kind == "R" else snapshots[0]["metadata"]["playthrough_id"])
        sequence=isinstance(snapshots,SnapshotSequence)
        self.dates = ([month_of(e['date']) for e in snapshots.manifest['snapshots']] if sequence else
                      [month_of(s["metadata"]["date"]) for s in snapshots])
        self.start = 0 if kind == "R" else self.dates[0]
        self.end = (1837 - 1337) * 12 if kind == "R" else self.dates[-1] + 1
        self.facts = sample_facts(facts, seed, omit_wc) if kind == "R" else []
        self.faith_groups = dict(faith_groups or {})
        if sequence:
            country_names,market_names,faiths=snapshots.summary()
            self.faith_groups.update(faiths)
        else:
            for snap in snapshots:
                self.faith_groups.update(snap.get('religion_groups',{}))
        self.names = {name: i for i, name in enumerate(graph.names)}
        self.country_names = sorted(set(country_names if sequence else {c for s in snapshots for c in s["countries"]} |
                                    {loc["owner"] for s in snapshots for loc in s["locations"].values() if loc.get("owner")}) |
                                    {f["country"]["key"] for f in self.facts if f["kind"] == "formation"})
        self.country_index = {name: i for i, name in enumerate(self.country_names)}
        self.market_names = market_names if sequence else sorted({m for s in snapshots for m in s["markets"]})
        self.market_index = {name: i for i, name in enumerate(self.market_names)}
        if merchant_archive is not None:
            if kind != "R":
                raise ValueError("merchant_archive applies only to R timelines")
            if merchant_archive.get("market_names") != self.market_names:
                raise ValueError("merchant_archive market_names do not match timeline market_names")
            self.merchant_archive = merchant_archive
            self.archive_months = [int(s["month"]) for s in merchant_archive["snapshots"]]
        else:
            self.merchant_archive = None
            self.archive_months = None
        self.fact_nodes = {}
        self.bound_fact_nodes = {}
        self.fact_effect_counts = {}
        attribute_index = {}
        for fact in self.facts:
            for key in ("location", "actor_location", "other_location", "new_capital"):
                if key in fact and fact[key] not in self.names:
                    raise ValueError(f"{fact['id']}: unknown {key} {fact[key]}")
            for key in ("actor_tag", "actor_country", "other_tag", "other_country"):
                if key in fact and fact[key] not in self.country_index:
                    raise ValueError(f"{fact['id']}: unknown {key} {fact[key]}")
            kind = fact["kind"]
            if kind == "ownership_region":
                selected = None
                for key, vals in fact["where"].items():
                    if key not in graph.attrs:
                        raise ValueError(f"{fact['id']}: unknown geographic selector {key}")
                    if key not in attribute_index:
                        table = {}
                        for v, val in enumerate(graph.attrs[key]):
                            table.setdefault(val, set()).add(v)
                        attribute_index[key] = table
                    values = vals if isinstance(vals, list) else [vals]
                    matches = set().union(*(attribute_index[key].get(val, set()) for val in values))
                    selected = matches if selected is None else selected & matches
                selected = (selected or set()) - {self.names[n] for n in fact.get("exclude_locations", ())}
            elif kind == "formation":
                capital = fact["country"]["capital"]
                if capital not in self.names:
                    raise ValueError(f"{fact['id']}: unknown formation capital {capital}")
                selected = {self.names[capital]}
            elif kind == "diplomacy_network":
                selected = set()
                for member in fact["members"]:
                    if "actor_location" in member:
                        selected.add(self.names[member["actor_location"]])
                    else:
                        key = member.get("actor_tag", member.get("actor_country"))
                        if key not in self.country_index:
                            raise ValueError(f"{fact['id']}: unknown network member {key}")
                        # A member identity is validated here; capitals are resolved in at().
                        selected.add(self.country_index[key])
            elif fact.get("location"):
                selected = {self.names[fact["location"]]}
            elif fact.get("new_capital"):
                selected = {self.names[fact["new_capital"]]}
            else:
                # Relationship/state facts affect countries' current capitals.
                selected = {0}
            if not selected:
                raise ValueError(f"{fact['id']}: fact affects zero locations")
            self.fact_nodes[fact["id"]] = np.array(sorted(selected), dtype=int)
            self.fact_effect_counts[fact["id"]] = len(selected)
        hash_payload = {"snapshots": ([snapshot_hash(e) for e in snapshots.manifest['snapshots']] if sequence else
                                      [s.get("_snapshot_sha256") or canonical_hash(s) for s in snapshots]),
                        "facts": list(facts), "faiths": self.faith_groups, "residency_power": residency_power}
        if merchant_archive is not None:
            hash_payload["merchant_archive"] = merchant_archive["archive_content_hash"]
            hash_payload["merchant_archive_file_sha256"] = merchant_archive["file_sha256"]
        self.hash = canonical_hash(hash_payload)
        self.cursor = -1
        self.signature = None
        self.state = None
        self._column_cache = {}

    def resolve_actor(self, record, owner, countries, prefix="actor"):
        location = record.get(prefix + "_location")
        if location is not None:
            return int(owner[self.names[location]])
        name = record.get(prefix + "_country", record.get(prefix + "_tag"))
        # Legacy relationship records used location as the other endpoint.
        if name is None and prefix == "other" and record.get("location"):
            return int(owner[self.names[record["location"]]])
        return self.country_index.get(name, -1) if name in countries else -1

    def snapshot_columns(self, cursor):
        """Decode immutable external columns once per snapshot, not per fact."""
        if cursor in self._column_cache:
            return self._column_cache[cursor]
        snap = self.snapshots[cursor]
        locs = snap['locations']
        missing = set(self.names) - locs.keys()
        if missing:
            raise ValueError(f"world snapshot misses {len(missing)} graph locations")
        owner = np.array([self.country_index.get(locs[n].get('owner'), -1) for n in self.graph.names], dtype=int)
        pop = np.array([locs[n]['population'] for n in self.graph.names], dtype=float)
        if np.any(~np.isfinite(pop)) or np.any(pop < 0):
            raise ValueError('invalid world population')
        market = np.array([self.market_index.get(locs[n].get('market'), -1) for n in self.graph.names], dtype=int)
        capitals = {self.country_index[c]:self.names[rec['capital']] for c,rec in snap['countries'].items()
                    if rec.get('capital') in self.names and c in self.country_index}
        markets = [dict(merchants={}, center=-1, present=False) for _ in self.market_names]
        for m, rec in snap['markets'].items():
            markets[self.market_index[m]] = dict(center=self.names.get(rec['center'], -1), present=True,
                merchants={self.country_index[c]:float(s) for c,s in rec['merchants'].items()
                           if c in self.country_index and s>0})
        links = [dict(kind=r['kind'], actor=self.country_index[str(r['actor'])],
                      other=self.country_index.get(str(r.get('other'))), fact_id=r['fact_id'], good=r.get('good'))
                 for r in snap.get('links',[]) if str(r.get('actor')) in self.country_index]
        roads = {}
        for a,b,kind in snap['roads']:
            if a in self.names and b in self.names:
                u,v = self.names[a],self.names[b]
                if u in self.graph.incoming[v]:roads[min(u,v),max(u,v)] = kind
        culture = [locs[n].get('culture') for n in self.graph.names]
        religion = [locs[n].get('religion') for n in self.graph.names]
        if any(pop[v]>0 and isinstance(r,str) and r.isdecimal() for v,r in enumerate(religion)):
            raise ValueError('Unresolved runtime religion ids; refresh formal world exports before simulating')
        base_raw = self.graph.attrs.get('raw_material') or [None]*self.graph.n
        result = dict(owner=owner, population=pop, market=market, capitals=capitals, markets=markets,
            countries=snap['countries'], links=links, roads=roads, culture=culture, religion=religion,
            religion_group=[self.faith_groups.get(r) for r in religion],
            raw_material=[locs[n].get('raw_material',base_raw[v]) for v,n in enumerate(self.graph.names)],
            date=snap['metadata']['date'])
        self._column_cache[cursor] = result
        while len(self._column_cache)>2:del self._column_cache[next(iter(self._column_cache))]
        return result

    def _build_regional_merchants(self, archive_cursor, owner, market, capitals, markets, residency_by_mc):
        """Merge compiled residencies with retained regional archive observations."""
        snap_arch = self.merchant_archive["snapshots"][archive_cursor]
        arch_countries = snap_arch["countries"]
        rf_cache = {}

        def _retained_frac(c_o, c_home):
            key = (c_o, c_home)
            if key not in rf_cache:
                crec = arch_countries.get(c_o)
                if not crec or len(crec["nodes"]) == 0:
                    rf_cache[key] = 1.0
                else:
                    nodes = crec["nodes"]
                    mask = owner[nodes] == c_home
                    rf_cache[key] = 1.0 if bool(mask.all()) else float(crec["pop_shares"][mask].sum())
            return rf_cache[key]

        arch_grouped = {}
        for e in snap_arch["entries"]:
            m_act = e["m_act"]
            v_home = e["v_home"]
            proj_loc = e["proj_loc"]
            center_node = markets[m_act]["center"]
            if center_node < 0:
                continue
            c_home = int(owner[v_home])
            if c_home < 0 or c_home == int(owner[center_node]):
                continue
            m_home = int(market[v_home])
            if m_home < 0 or m_home == m_act:
                continue
            if int(owner[proj_loc]) != c_home:
                continue
            rf = _retained_frac(e["c_o"], c_home)
            if rf <= 0.0:
                continue
            eff_share = e["w_share"] * rf
            if eff_share <= 0.0:
                continue
            gkey = (m_act, c_home, v_home)
            grp = arch_grouped.get(gkey)
            if grp is None:
                arch_grouped[gkey] = {"share": eff_share, "m_home": m_home, "ids": [e["id"]]}
            else:
                grp["share"] += eff_share
                grp["ids"].append(e["id"])

        entries = []
        for (m_act, actor), fact_ids in sorted(residency_by_mc.items()):
            center_node = markets[m_act]["center"]
            if center_node >= 0 and int(owner[center_node]) == actor:
                continue
            v_cap = capitals.get(actor, -1)
            if v_cap >= 0 and int(market[v_cap]) >= 0 and int(market[v_cap]) != m_act and (m_act, actor, v_cap) in arch_grouped:
                grp = arch_grouped.pop((m_act, actor, v_cap))
                arch_share = grp["share"]
                entries.append(dict(
                    m_act=m_act, c_home=actor, v_home=v_cap, m_home=grp["m_home"],
                    share=max(self.residency_power, arch_share),
                    res_share=self.residency_power, arch_share=arch_share,
                    res_facts=list(fact_ids), arch_ids=grp["ids"],
                ))
            else:
                v_use = v_cap if (v_cap >= 0 and int(market[v_cap]) >= 0 and int(market[v_cap]) != m_act) else -1
                m_home_use = int(market[v_use]) if v_use >= 0 else -1
                entries.append(dict(
                    m_act=m_act, c_home=actor, v_home=v_use, m_home=m_home_use,
                    share=self.residency_power,
                    res_share=self.residency_power, arch_share=0.0,
                    res_facts=list(fact_ids), arch_ids=[],
                ))

        for (m_act, c_home, v_home), grp in sorted(arch_grouped.items()):
            entries.append(dict(
                m_act=m_act, c_home=c_home, v_home=v_home, m_home=grp["m_home"],
                share=grp["share"],
                res_share=0.0, arch_share=grp["share"],
                res_facts=[], arch_ids=grp["ids"],
            ))

        entries.sort(key=lambda r: (r["m_act"], r["c_home"], r["v_home"]))

        mc_totals = {}
        for rec_e in entries:
            if not (rec_e["res_facts"] or (rec_e["v_home"] >= 0 and rec_e["v_home"] == capitals.get(rec_e["c_home"], -1))):
                continue
            mc_key = (rec_e["m_act"], rec_e["c_home"])
            prev = mc_totals.get(mc_key)
            if prev is None:
                mc_totals[mc_key] = [rec_e["res_share"], rec_e["arch_share"]]
            else:
                prev[0] = max(prev[0], rec_e["res_share"])
                prev[1] += rec_e["arch_share"]
        for (m_act, c_home), (r_sh, a_sh) in mc_totals.items():
            table = markets[m_act]["merchants"]
            table[c_home] = max(table.get(c_home, 0.), max(r_sh, a_sh))

        by_market = [[] for _ in markets]
        reverse_by_market = [[] for _ in markets]
        for rec_e in entries:
            m_act = rec_e["m_act"]
            if rec_e["v_home"] >= 0:
                by_market[m_act].append(rec_e)
            if rec_e["res_facts"] or (
                rec_e["v_home"] >= 0
                and rec_e["m_home"] >= 0
                and markets[rec_e["m_home"]]["center"] == rec_e["v_home"]
            ):
                reverse_by_market[m_act].append(rec_e)

        return dict(
            archive_date=snap_arch["date"],
            archive_month=snap_arch["month"],
            entries=entries,
            by_market=by_market,
            reverse_by_market=reverse_by_market,
        )

    def at(self, month):
        cursor = max((i for i, t in enumerate(self.dates) if t <= month), default=-1)
        if cursor < 0:
            raise ValueError("no world snapshot at or before requested month")
        active = [f for f in self.facts if f["start_month"] <= month < f["end_month"]]
        if self.merchant_archive is not None:
            archive_cursor = max((i for i, t in enumerate(self.archive_months) if t <= month), default=0)
            signature = (cursor, archive_cursor, tuple(f["id"] for f in active))
        else:
            archive_cursor = -1
            signature = (cursor, tuple(f["id"] for f in active))
        if signature == self.signature:
            return self.state, False
        columns = self.snapshot_columns(cursor)
        owner,pop,market = (columns[k].copy() for k in ('owner','population','market'))
        capitals = dict(columns['capitals'])
        markets = [dict(rec, merchants=dict(rec['merchants'])) for rec in columns['markets']]
        links = [dict(r) for r in columns['links']]
        countries = {c:{k:(deepcopy(v) if isinstance(v,(list,dict)) else v) for k,v in rec.items()}
                     for c,rec in columns['countries'].items()}
        resolved = {}
        effects = {}
        # Country identity exists for the entire active month, including when
        # a same-date territory record precedes its formation in the JSON file.
        for fact in active:
            if fact["kind"] == "formation":
                rec = deepcopy(fact["country"])
                name = rec.pop("key")
                rec["tag"] = name
                countries[name] = rec
                capitals[self.country_index[name]] = self.names[rec["capital"]]
                effects[fact["id"]] = 1
        for fact in sorted(active,key=lambda f:f["start_month"]):
            kind = fact["kind"]
            if kind == "formation":
                continue
            if kind == "diplomacy_network":
                continue
            actor = self.resolve_actor(fact, owner, countries)
            resolved[fact["id"]] = actor
            if actor < 0:
                effects[fact["id"]] = 0
                continue
            if kind in ("ownership", "ownership_region"):
                targets = self.fact_nodes[fact["id"]]
                previous = fact.get("previous_owner_tags", fact.get("previous_owner_tag"))
                if previous:
                    if fact["id"] not in self.bound_fact_nodes:
                        # 2026-10-21 user amendment: bind the predecessor test
                        # to the world immediately before activation. Earlier
                        # facts may expire at exactly this boundary.
                        if fact["start_month"] > 0:
                            before, _ = self.at(fact["start_month"] - 1)
                            prior_owner = before.owner
                        else:
                            prior_owner = columns['owner']
                        previous = previous if isinstance(previous, list) else [previous]
                        indices = [self.country_index[t] for t in previous if t in self.country_index]
                        self.bound_fact_nodes[fact["id"]] = targets[np.isin(prior_owner[targets], indices)]
                    targets = self.bound_fact_nodes[fact["id"]]
                owner[targets] = actor
                effects[fact["id"]] = len(targets)
            elif kind == "state_religion":
                countries[self.country_names[actor]]["religion"] = fact["religion"]
                countries[self.country_names[actor]].pop("religion_group", None)
                effects[fact["id"]] = int(actor in capitals)
            if fact.get("new_capital") and kind in ("capital", "ownership", "ownership_region"):
                capitals[int(actor)] = self.names[fact["new_capital"]]
                effects[fact["id"]] = 1
        # R resident shares come only from documented communities, never territory.
        residency_by_mc = {}
        if self.kind == "R":
            for rec in markets:
                rec["merchants"] = {}
        for fact in sorted(active, key=lambda f: f["start_month"]):
            kind = fact["kind"]
            if kind == "diplomacy_network":
                members = {self.resolve_actor(r, owner, countries) for r in fact["members"]} - {-1}
                for a in members:
                    for b in members - {a}:
                        links.append(dict(kind="diplomacy", actor=a, other=b, fact_id=fact["id"], good=None))
                effects[fact["id"]] = len({capitals[c] for c in members if c in capitals})
                continue
            if kind not in ("residency", "marriage", "diplomacy", "reform", "ban", "ceremony"):
                continue
            actor = self.resolve_actor(fact, owner, countries)
            resolved[fact["id"]] = actor
            target = self.names.get(fact.get("location"), -1)
            if actor < 0:
                effects[fact["id"]] = 0
                continue
            if kind == "residency" and target >= 0 and market[target] >= 0:
                effects[fact["id"]] = 1
                if owner[target] != actor:
                    m_target = int(market[target])
                    table = markets[m_target]["merchants"]
                    table[int(actor)] = max(table.get(int(actor),0.),self.residency_power)
                    residency_by_mc.setdefault((m_target, int(actor)), []).append(fact["id"])
            elif kind in ("marriage", "diplomacy", "reform", "ban", "ceremony"):
                other = self.resolve_actor(fact, owner, countries, "other")
                good = fact.get("good")
                if good == "all":
                    good = None
                links.append({"kind": kind, "actor": int(actor), "other": other if other >= 0 else None,
                              "fact_id": fact["id"], "good": good})
                if other >= 0 and kind in ("marriage", "diplomacy"):
                    links.append(dict(links[-1], actor=other, other=int(actor)))
                effects[fact["id"]] = len({capitals[c] for c in (actor, other) if c in capitals})
        # O exports already contain real shares; R has a common measured share.
        # Neither is renormalized after removing territorial residents.
        capitals = {c: v for c, v in capitals.items() if owner[v] == c}
        regional_merchants = (
            self._build_regional_merchants(archive_cursor, owner, market, capitals, markets, residency_by_mc)
            if self.merchant_archive is not None else None
        )
        territories = [set() for _ in markets]
        if self.kind != "R":
            valid = (owner>=0)&(market>=0)&(pop>0)
            if np.any(valid):
                count = len(self.country_names)
                for value in np.unique(market[valid]*count+owner[valid]).tolist():
                    m,c = divmod(value,count)
                    territories[m].add(c)
        self.state = WorldState(owner, pop, market, capitals, countries, markets, dict(columns['roads']),
                                columns['culture'].copy(), columns['religion'].copy(), columns['religion_group'].copy(),
                                columns['raw_material'].copy(), links, [f['id'] for f in active], columns['date'],
                                territories, effects, regional_merchants)
        self.signature, self.cursor = signature, cursor
        return self.state, True


def weighted_means(values, groups, population, size):
    valid = groups >= 0
    weights = np.bincount(groups[valid], weights=population[valid], minlength=size)
    sums = np.bincount(groups[valid], weights=population[valid] * values[valid], minlength=size)
    means=np.divide(sums,weights,out=np.zeros(size),where=weights>0)
    positive=valid & (population>0)
    lower,upper=np.full(size,np.inf),np.full(size,-np.inf)
    np.minimum.at(lower,groups[positive],values[positive])
    np.maximum.at(upper,groups[positive],values[positive])
    # A weighted mean is in its contributors' convex hull. In particular,
    # constant 45 must remain exactly 45, not 44.99999999999998.
    means=np.where(weights>0,np.clip(means,lower,upper),0.)
    return means, weights


def foreign_merchants(state, market):
    """Positive resident shares with no populated territory in this market."""
    territories = getattr(state, "territory_by_market", None)
    present = (territories[market] if territories is not None else
               set(map(int, state.owner[(state.market == market) & (state.population > 0)])))
    rec = state.markets[market]
    center = rec.get("center", -1)
    sovereign = int(state.owner[center]) if center >= 0 else -1
    return {c: s for c, s in rec["merchants"].items() if s > 0 and c not in present and c != sovereign}
