"""Full restored tooltips observe beta+Engel results; no identity system returns."""
import subprocess
import sys
import unittest
from pathlib import Path
from copy import deepcopy
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from test_sol_substitution import parse,Scope
import test_sol_beta_engel_diagnostic as beta_helpers
import test_sol_engel_runtime as engel_helpers
from test_sol_engel_runtime import EngelRuntime
from sol_engel_runtime import POOLS,pool
ROOT=Path(__file__).resolve().parents[1]
BEFORE=ROOT/'docs/analysis/engel_tooltips_no_profile_restore_20261118/before_generated'

class TooltipRestoreTests(unittest.TestCase):
    @pytest.mark.slow
    def test_five_targets_economic_state_matches_pre_restore(self):
        helper=beta_helpers.BetaEngelDiagnosticTests()
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            with self.subTest(target=target):
                rows,kwargs,spend,profile=helper.rows_target(target)
                current=helper.runtime(rows,kwargs,spend,profile,target=target)
                before=helper.runtime(rows,kwargs,spend,profile,target=target)
                names=['src/stable/in_game/common/scripted_effects/C_SOL_substitution.txt']
                extra={'sol_standalone':['C_SOL_substitution.txt'],
                       'sol_pp_compatibility_submod':['zz_A_SOL_economy_effects.txt'],
                       'sol_mnt_compatibility_submod':['zz_SOL_MnT_compat_effects.txt'],
                       'sol_jtg_compatibility_submod':['zz_SOL_JTG_substitution.txt','zz_A_SOL_economy_effects.txt']}.get(target,[])
                names += ['src/'+target+'/in_game/common/scripted_effects/'+name for name in extra]
                for name in names:
                    path = BEFORE/name
                    # Generated pre-restore samples are optional; pin the last persisted reader
                    # for clean checkouts so the comparison always has an independent reference.
                    data = path.read_bytes() if path.exists() else subprocess.check_output(
                        ['git', 'show', f'346c3f0f1cc77517e36baa38f2eb31cbf813eb77:{name}'], cwd=ROOT)
                    before.effects.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(data.decode('utf-8-sig'))})
                a=helper.scenario(current,rows);b=helper.scenario(before,rows)
                for loc in (*a.locations,*b.locations):loc.variables.update(test_need=.5,test_daily=1.5,test_luxury=2.)
                for enabled in (True,True,False,True):
                    current.enabled=before.enabled=enabled
                    current.run('sol_refresh_country_substitution',a);before.run('sol_refresh_country_substitution',b)
                    self.assertEqual(helper.economic(a),helper.economic(b))
                    for la,lb in zip(a.locations,b.locations):
                        spending = current.measure_unit_spending(la)
                        before.run('sol_compute_substitute_unit_spending',lb)
                        for pop in ('nobles','clergy','burghers','laborers','peasants','soldiers','tribesmen'):
                            self.assertAlmostEqual(spending[pop],lb.variables['sol_unit_spending_'+pop])
                    self.assertFalse(current.local_context)
                # Country row amounts must be the exact observed T sums, not recomputed market-price costs.
                quantities = {good: q for good, _, q in rows}
                for good in current.prices:
                    if 'sol_engel_total_good_'+good not in a.variables:
                        self.assertTrue(all(q[p]==0 for g,price,q in rows if g==good for p in q))
                        continue
                    total=a.variables['sol_engel_total_good_'+good]
                    supported = {pool(pop) for pop, quantity in quantities[good].items() if round(quantity, 5) > 0}
                    self.assertAlmostEqual(total, sum(a.variables[f'sol_engel_{estate}_good_{good}']
                                                      for estate in supported))
                engel_helpers.EngelTests().assert_sorted_goods(current,a)

    @pytest.mark.slow
    def test_old_display_schema_is_rejected_but_pp_remains_ready(self):
        rt,c,l,m=engel_helpers.EngelTests().fixture();rt.run('sol_solve_country_pop_demand',c)
        for scope in (c,l):
            self.assertEqual(rt.value('sol_pp_ready_display',scope),1)
            self.assertEqual(rt.value('sol_engel_ready_display',scope),1)
            scope.variables['sol_engel_ui_schema']-=100000000
            self.assertEqual(rt.value('sol_engel_ready_display',scope),0)
            self.assertEqual(rt.value('sol_pp_ready_display',scope),1)
        c.variables['sol_engel_goods_ui_schema']-=100000000
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        rt.run('sol_solve_country_pop_demand',c)
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),1)

    @pytest.mark.slow
    def test_actual_local_country_rows_expand_their_attached_children(self):
        from gui import GuiDB,Expander,collect_files
        from engine import Engine
        from data import Evaluator,Formats,Loc,TextIcons
        from test_sol_engel_ui import visible_elements,bind_sorted_goods
        rt,c,l,m=engel_helpers.EngelTests().fixture();rt.run('sol_solve_country_pop_demand',c)
        db=GuiDB(collect_files(mod_root=ROOT/'src/stable'));log=[];ex=Expander(db,log);loc=Loc()
        for path in (ROOT/'src/stable/main_menu/localization/english').glob('*.yml'):
            for line in path.read_text(encoding='utf-8-sig').splitlines():
                match=Loc.LINE_RE.match(line)
                if match:loc.d[match[1]]=match[2].replace('\\n','\n')
        cv={key:rt.value(key,c) for key in rt.script_values if key.startswith(('sol_pp_','sol_engel_')) and key.endswith('_display')}
        lv={key:rt.value(key,l) for key in rt.script_values if key.startswith(('sol_pp_','sol_engel_')) and key.endswith('_display')}
        mocks=[(r"Player\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)",lambda m:cv[m[1]]),
               (r"Location\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)",lambda m:lv[m[1]]),
               (r"(?:Player|Location\.GetOwner)\.GetGovernment\.GetEstateFromKey\('[^']+'\)\.ExistsForCountry",True),
               (r"UIAction\.HasAnyClickModifierAvailable",False)]
        ev=Evaluator(mocks,loc,log);bind_sorted_goods(ev,rt,c,loc);engine=Engine(ex,ev,loc,Formats(),TextIcons(),1)
        for filename,values in [('src/stable/in_game/gui/SOL_economy_local.gui',lv),('src/stable/in_game/gui/panels/situation/global_living_standard.gui',cv)]:
            path=ROOT/filename
            def walk(nodes):
                for n in nodes:
                    yield n
                    if isinstance(n.value,list):yield from walk(n.value)
            node=next(n for n in walk(parse(path.read_text(encoding='utf-8-sig'))) if n.key=='widget' and any(x.key=='name' and x.value.strip('"')=='sol_balance_estate_row_nobles' for x in n.value))
            row=ex.build(node.key,node.value,{},str(path),node.line)
            child=ex.build_lazy(row.tooltipwidget)
            w,h=engine.measure(child,None)['hint'];engine.place(child,0,0,w,h)
            budget=next(e for e in visible_elements(engine,child) if e.props.get('name')=='sol_engel_budget_sum')
            self.assertIn(f"{values['sol_engel_nobles_sum_display']:.2f}",engine.text_of(budget))
            self.assertGreater(values['sol_pp_nobles_y_display'],0)

    @pytest.mark.slow
    def test_actual_base_plus_jtg_hud_nested_tooltip(self):
        import gen_sol_jtg_compat as jtg
        rows=jtg._combined_good_rows(jtg._load_rows());rt=EngelRuntime(rows)
        rt.target = 'sol_jtg_compatibility_submod'
        rt.globals['sol_market_substitution_initialized'] = 1.
        for path in ((ROOT/'src/sol_jtg_compatibility_submod/in_game/common/scripted_effects/zz_SOL_JTG_substitution.txt'),):
            rt.effects.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(path.read_text(encoding='utf-8-sig'))})
        for path in (ROOT/'src/sol_jtg_compatibility_submod/in_game/common/script_values').glob('*.txt'):
            rt.script_values.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(path.read_text(encoding='utf-8-sig'))})
        from sol_substitution import render_modifiers
        from sol_substitution_profile import load_jtg_profile
        rt.auto_modifiers={n.key:n.value for n in parse(render_modifiers(profile=load_jtg_profile()))}
        c=Scope('country');m=rt.market(dict.fromkeys(rt.prices,1));l=Scope('location',owner=c,market=m,pops={'nobles':10});c.locations=[l]
        for estate in POOLS:
            l.variables['input_'+estate]=sum(rt.quantities[f'sol_unit_consumption_{p}_{g}']*rt.prices[g]*l.pops.get(p,0) for p in ('nobles','clergy','burghers','laborers','peasants','soldiers','tribesmen') if pool(p)==estate for g in rt.prices)*1.37
        rt.run('sol_solve_country_pop_demand',c)
        engel_helpers.EngelTests().assert_jtg_hud_cached_display(rt,c)

if __name__=='__main__':unittest.main()
