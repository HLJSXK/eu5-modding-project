# EU5 Modding Project — Claude Instructions

## Shared EU5 Base (required)

Read `.eu5-base/CLAUDE.md` and `.eu5-base/docs/knowledge/BRIEF.md` together with this project's instructions and `docs/knowledge/BRIEF.md`. Run `python scripts/bootstrap_base.py` after cloning if `.eu5-base/` is absent. Use `scripts/ai_context.py --changed` or `--files ...` before non-trivial edits; its knowledge loader combines shared and workspace-specific rules.


## Session Start

For any non-trivial task, read `docs/knowledge/BRIEF.md` first. It is a compact summary of all known EU5 gotchas, valid enums, and scope rules. This avoids re-exploring docs for patterns already discovered.

**GUI work** (any `.gui` file, GUI expression, tooltip, panel layout, or GUI-displayed localization): also read
`docs/guides/EU5_GUI_Modding_Guide.md` before writing code. It holds the in-game-verified layout, texture, text and
number-format rules, and routes to the GUI renderer in `ai_gui_assessment/renderer/`, which reproduces the game's
GUI from the real game files so a change can be checked before launching the game.

## Task context and knowledge maintenance

Before any nontrivial analysis, read-only investigation or edit, explicitly pass a concise summary of the user's request (preserving actual topic words such as 性能 or 复杂度 rather than generalizing them to "review project") to `scripts/ai_context.py --task "<task summary>"`. The tool does not automatically read the chat. Refresh context whenever task scope changes. Once relevant files are known, rerun with `--task` and `--files <paths>` together; use `--full` when the matched risk-card text should be inlined. Read the resulting risk cards and required alerts before substantive work.

Capture concrete experience and user constraints in the matching risk card, with evidence and both task-keyword and file-path routes in `docs/knowledge/context_routes.yaml`. Verify natural-language activation, file activation and a negative example. Follow existing trigger conditions for anti_patterns, workflow learning records and generated BRIEF updates. Keep only cross-task workflow in CLAUDE.md; do not accumulate domain-specific operating rules here. See `docs/guides/AI_Tool_Workflow_Prompt.md` for this project's context-maintenance procedure.

## EU5 Syntax Rules

EU5 uses the Jomini engine. Do NOT assume EU4 syntax works.

## The 3-Step Resolution Rule

When writing or modifying EU5 scripts, follow this sequence:

1. **Direct Edit** — only if you are 100% certain about the syntax.
2. **Consult Docs** — read `.eu5-base/reference_official_defines/` first if unsure.
3. **Consult Source** — search `.eu5-base/reference_game_files/` and `.eu5-base/reference_mods/` if Step 2 is insufficient.

## Mandatory Reference Categories (Step 1 FORBIDDEN)

For the categories below, you MUST go to Step 2 or 3 before writing any code. No exceptions.

- `blockoverride` block names and their allowed child properties
- `custom_tooltip` key formats (dotted suffixes, etc.)
- `situation_card_common` / `card_common` GUI template structure
- `location_rank:*` enum values
- Any `static_modifier`, `country_modifier`, `location_modifier` name
- Any `scripted_trigger` or `scripted_effect` not defined in this mod
- Localization YAML encoding and quote character rules
- GUI expression syntax (`GetVariable`, `.IsSet`, `MakeScope`, etc.)
- Any `type` / `template` used in a `.gui` file — print its resolved definition with
  `& $env:EU5_PYTHON ai_gui_assessment/renderer/guidef.py <name>` instead of guessing its blocks
- Any GUI icon display — check `.eu5-base/reference_game_files/game/main_menu/gui/shared/font_icons.gui`
  for `@xxx!` inline syntax **before** using icon widgets or custom solutions

## Critical EU5 Gotchas

- **Location `auto_modifiers` are NON-FUNCTIONAL** — use `main_menu/common/static_modifiers/` instead; for existing modifiers prefer a minimal `TRY_INJECT` delta, while new objects need `game_data = { category = location }`
- **`location_rank` enum** — valid values are `rural_settlement`, `town`, `city`, and `megalopolis` (EU4 names like `village` cause silent failures)
- **Localization YAML** — must be UTF-8 BOM (not plain UTF-8); only straight ASCII double-quotes `"` are valid
- **`custom_tooltip`** — never remove it; dotted suffix format IS valid in event options; verify key format before changing
- **Pre-test validation** — run `$env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/validate.py --changed` before launching the game

## GUI Icon Display Rule

When displaying an icon in the UI, follow this exact priority order and stop at the first tier that works:

1. **`@icon_name!` inline syntax** — Check `.eu5-base/reference_game_files/game/main_menu/gui/shared/font_icons.gui`
   for the icon name. Use in `raw_text` / `text` GUI fields and localization YAML values.
   Requires zero new code and no widget overhead.
   **Goods icons are the exception:** `@<goods_key>!` (e.g. `@wheat!`, `@camels!`) is registered by the engine
   from the goods database and is NOT listed in `font_icons.gui`; check `in_game/common/goods/` instead.
2. **Icon widget** — Use `icon = { texture = "..." }` or equivalent widget when the display context
   cannot use inline text (e.g. standalone widget placement), or when the icon is not in `font_icons.gui`.
3. **From scratch** — Only if tiers 1 and 2 both fail: define a new `texticon` block in a `.gui` file
   or create a new sprite. This is the most expensive option and requires explicit justification.

Before using tier 2 or 3, you MUST output a verification line confirming the icon is absent from `font_icons.gui`.

## Declarative Verification Requirement

Before writing code that falls under the above categories, output this line first:

> **Verification** — Step [2/3], Reference: `[file:line]`, Quote: `"[exact text from source]"`

If no reference is found:

> **Verification** — FAILED. Cannot verify `[syntax]`. Asking user before proceeding.

Then stop. Do not guess.

## Bug Fix Rule

When a script/GUI pattern causes a bug: verify and replace with correct syntax. Do NOT remove the feature. Removal is only allowed if Steps 2 and 3 both fail to find any reference, and the user is explicitly told.

## Python Script Requirements

Every new Python script in `scripts/` **must** include the following block immediately after the stdlib imports, before any module-level code:

```python
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
```

`import sys` must also be present (add it if not already there). This is mandatory because Claude's Bash tool and Stop hooks run scripts via a non-TTY pipe; Python then falls back to the system locale encoding (GBK on Chinese Windows), causing `UnicodeEncodeError` for any non-ASCII output.

Also, always run scripts by directly invoking the `eu5` environment's `python.exe`, with UTF-8 enabled. In PowerShell, set `$env:EU5_PYTHON` to the absolute path of the `eu5` env's `python.exe` (for example, a `...\envs\eu5\python.exe` path), then run `$env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/...`. Do not use `conda run`; it is unstable in this project. Do not use bare `python` unless the active shell already resolves it to the `eu5` environment's `python.exe`.

## Path Mapping

- `docs/` — project docs; full workflow guide at `docs/guides/AI_Tool_Workflow_Prompt.md`
- `docs/guides/EU5_GUI_Modding_Guide.md` — verified GUI rules and the entry point for all GUI work
- `docs/knowledge/` — structured anti-patterns and enum whitelists; `BRIEF.md` is the compact session reference
- `ai_gui_assessment/` — GUI renderer (`renderer/`), in-game reference screenshots, and the GUI research notes behind the guide
- `.eu5-base/reference_official_defines/` — official define/type reference files
- `.eu5-base/reference_game_files/` — vanilla script source files (text only; textures/fonts are read from the installed game folder)
- `.eu5-base/reference_mods/` — community mod examples (`3698931463` is an old published copy of SOL itself, not independent evidence)

## Knowledge Capture

Knowledge capture is triggered by **either** of the following:

- You used Step 2 or Step 3 verification and discovered a new pattern.
- You fixed a runtime engine error (from `error.log` or in-game logs) that revealed an undocumented EU5 engine behavior — regardless of whether Steps 2/3 were consulted.

When triggered, do ALL of:

1. Add an entry to `docs/knowledge/anti_patterns.yaml` (copy the format of existing entries).
2. Add a row to the "Documented Violations" table in `docs/guides/AI_Tool_Workflow_Prompt.md`.
3. Update `docs/technical/EU5_Modding_Knowledge_Base.md` if the pattern is broadly applicable.
   For GUI rules, update `docs/guides/EU5_GUI_Modding_Guide.md` instead, marking the evidence level
   (in-game screenshot / source / inferred); if the GUI renderer got it wrong, fix the renderer too.
4. Run `$env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_brief.py` to regenerate `docs/knowledge/BRIEF.md`.

For minor discoveries (single modifier name, single typo fix), steps 1 and 4 only.

**Do not wait for the user to ask.** Knowledge capture must happen in the same response as the fix, before the task is marked complete.

## Project Overview Update Protocol

After completing any task you MUST read `docs/knowledge/PROJECT_OVERVIEW.md` and decide whether an update is needed.

### When to update

Update when any of the following are true for this session:
- A new gameplay system, feature, or mechanic was added or significantly changed in `src/`
- A directory was created, renamed, or deleted anywhere in `src/`
- A new Python script was added to `scripts/`, or an existing script's purpose or output changed
- A new tool was added to `tools/`

### When NOT to update

Do NOT update for:
- Changes confined to `docs/`, `reference_*/`, or other non-mod support files
- Localization text edits (wording changes, not feature existence)
- Bug fixes that correct behavior without adding or removing features
- Style or formatting changes with no functional effect

### What to write

`PROJECT_OVERVIEW.md` describes the **complete current project state**, not the changes made this session.
- Describe what features EXIST NOW — add new ones, update changed ones, remove deleted ones.
- Keep descriptions concise (1–2 sentences per feature, one-line per directory entry).
- Update the "Last updated" date at the top of the file.

### After updating

Run `$env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_brief.py` to regenerate `docs/knowledge/BRIEF.md`.

## Shared EU5 base (required)

This workspace uses the shared `eu5-modding-base` repository through `.eu5-base`. At session start, read `.eu5-base/CLAUDE.md` and `.eu5-base/AGENTS.md`, then read this workspace's `CLAUDE.md` and `AGENTS.md` (if present). Read both `.eu5-base/docs/knowledge/BRIEF.md` and the workspace `docs/knowledge/BRIEF.md`; the shared and local instructions are cumulative.

For uncertain EU5 syntax, consult `.eu5-base/reference_official_defines/`, then `.eu5-base/reference_game_files/`, then `.eu5-base/reference_mods/`. Shared technical references are under `.eu5-base/docs/technical/`, including `EU5_Modding_Knowledge_Base.md`, `EU5_Modding_Knowledge_Base_SOL_Addendum.md` (SOL-specific evidence retained for reference), and `EU5_Mod_Framework_Guide.md`. Keep workspace-specific implementation and design notes local.

For GUI work, read `.eu5-base/docs/guides/EU5_GUI_Modding_Guide.md` first, then this workspace's GUI supplement (`docs/guides/EU5_GUI_Modding_Guide.md` and, where present, `docs/guides/EU5_GUI_SOL_Notes.md`). Use the renderer entry points documented by the base guide and workspace routes.

If `.eu5-base` is missing, run `scripts/bootstrap_base.py` and restart; do not proceed with local-only knowledge. Before non-trivial edits, run the workspace task-context command; it must merge base and local anti-patterns, routes, and risk cards. After knowledge/workflow edits, regenerate the relevant base and workspace briefs and run both-root knowledge tests.
