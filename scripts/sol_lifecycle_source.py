"""Render SOL-owned lifecycle blocks in the mixed native definition files."""
import re
import sys
from textwrap import indent

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def replace_block(source, body):
    # Native sections use a closing brace at the declaration's indentation.
    header = body.splitlines()[0]
    indent = header[:len(header) - len(header.lstrip())]
    pattern = rf"^{re.escape(header)}.*?^{indent}\}}$"
    updated, count = re.subn(pattern, lambda _: body, source, flags=re.MULTILINE | re.DOTALL)
    if count != 1:
        raise ValueError(f"Expected one native block {header!r}, found {count}")
    return updated


def global_monthly(standalone):
    # World scope. Never depend on situation visibility or Obsession startup.
    body = """		if = {
			limit = { OR = { current_month = 1 NOT = { has_global_variable = sol_market_pop_demand_maps_initialized } } }
			sol_refresh_market_pop_demand_maps = yes
		}
		every_country = {
			if = {
				limit = { total_population > 0 }
				if = {
					limit = { is_human = yes }
					gls_compute_panel_display = yes
					if = {
						limit = { OR = { current_month = 1 NOT = { has_variable = gls_country_final_demand_scale_avg } } }
						gls_accumulate_panel_stats = yes
					}
				}
			}
		}
		# Annual HUD ranking reads completed country caches only; no territory scan.
		if = { limit = { current_month = 1 } sol_ls_recalculate_world_ranking = yes }"""
    if not standalone:
        body = """		if = {
			limit = { sol_sol_is_on = yes }
""" + indent(body, "\t") + """
		}
		else = { sol_migrate_sparse_maps = yes }"""
    registration = """weather_monthly_pulse = {
	on_actions = { sol_economy_global_monthly_pulse }
}"""
    action = """sol_economy_global_monthly_pulse = {
	effect = {
""" + body + """
	}
}"""
    return registration, action


def lifecycle_outputs(common, standalone):
    monthly = """sol_local_pop_demand_monthly_pulse = {{
	trigger = {{
		total_population > 0
		num_locations > 0{master_gate}
		OR = {{
			is_human = yes{reduced_admission}
			has_variable = sol_needs_monthly_recalc
			NOT = {{ has_variable = sol_country_demand_solve_status }}
			NOT = {{ has_variable = sol_ai_long_mod_applied }}
			AND = {{
				current_date >= 1337.5.1
				NOT = {{ has_variable = sol_estate_building_maintenance_initialized }}
			}}
		}}
	}}
	effect = {{
		# Initialize the yearly estate-building maintenance cache if missing.
		if = {{
			limit = {{
				current_date >= 1337.5.1
				NOT = {{ has_variable = sol_estate_building_maintenance_initialized }}
			}}
			sol_update_estate_building_maintenance = yes
			set_variable = {{ name = sol_estate_building_maintenance_initialized value = 1 }}
		}}
		# An old save or a controller change can reuse this country's last solve.
		if = {{
			limit = {{
				OR = {{
					is_human = yes{reduced_solve}
					has_variable = sol_needs_monthly_recalc
					NOT = {{ has_variable = sol_country_demand_solve_status }}
				}}
			}}
			sol_update_local_pop_demand_modifiers = yes
		}}
		else = {{ sol_apply_local_pop_demand_modifiers = yes }}
	}}
}}""".format(
        master_gate="" if standalone else "\n\t\tsol_sol_is_on = yes",
        reduced_admission="" if standalone else "\n\t\t\tsol_ai_reduced_freq_is_on = no",
        reduced_solve="" if standalone else "\n\t\t\t\t\tsol_ai_reduced_freq_is_on = no",
    )
    repair = """sol_repair_location_modifiers_on_owner_change = {{
	effect = {{
		if = {{
			limit = {{ {clear_gate} }}
			remove_location_modifier = sol_local_pop_demand_modifier
			sol_clear_location_living_standard_modifiers = yes
		}}
		else_if = {{
			limit = {{ exists = owner is_land = yes }}
			if = {{
				limit = {{ NOT = {{ has_variable = sol_location_final_demand_scale }} }}
				sol_count_location_estate_buildings = yes
				# Cold owners already qualify for the next populated monthly pulse.
				if = {{
					limit = {{ owner = {{ has_variable = sol_country_demand_solve_status }} }}
					sol_initialize_acquired_location = yes
				}}
			}}
			else_if = {{
				limit = {{ has_variable = sol_location_raw_demand_scale }}
				set_variable = {{ name = sol_location_final_demand_scale value = var:sol_location_raw_demand_scale }}
				set_variable = {{ name = sol_location_pop_demand_modifier_size value = {{ value = var:sol_location_raw_demand_scale subtract = 1 }} }}
			}}
			sol_apply_cached_location_modifiers = yes
		}}
	}}
}}""".format(
        clear_gate="NOT = { exists = owner }" if standalone else "OR = { NOT = { exists = owner } sol_sol_is_on = no }",
    )
    inactive = "num_locations = 0 total_population = 0"
    cleanup = """sol_substitution_cleanup_monthly_pulse = {{
	trigger = {{ {cleanup_gate} }}
	effect = {{
		remove_variable = sol_ai_long_mod_applied
		sol_clear_country_substitution = yes{disable_locations}
	}}
}}""".format(
        cleanup_gate=inactive if standalone else f"OR = {{ sol_sol_is_on = no AND = {{ {inactive} }} }}",
        disable_locations="" if standalone else """
		if = {
			limit = { sol_sol_is_on = no }
			every_owned_location = {
				remove_location_modifier = sol_local_pop_demand_modifier
				sol_clear_location_living_standard_modifiers = yes
			}
		}""",
    )
    actions = common / "on_action/SOL_economy_on_actions.txt"
    source = actions.read_text(encoding="utf-8-sig").replace(
        "# Native location root. Uncached acquisitions request one full solve for the new owner.",
        "# Native location root. Warm owners initialize uncached land locally.",
    )
    for body in (monthly, repair, cleanup):
        source = replace_block(source, body)
    # Both declarations are generated here. Keep the rest of the mixed file intact.
    for declaration in global_monthly(standalone):
        header = declaration.splitlines()[0]
        if header in source:
            source = replace_block(source, declaration)
        else:
            source = source.rstrip() + "\n\n" + declaration + "\n"
    yield actions, source

    # These getters belonged to the old building-count representation.
    values = common / "script_values/SOL_pop_values.txt"
    yield values, re.sub(r"(?ms)^local_sol_(?:nobles|clergy|burghers|commoners|tribesmen)_estate_buildings = \{.*?^\}\n\n",
                         "", values.read_text(encoding="utf-8-sig"))
