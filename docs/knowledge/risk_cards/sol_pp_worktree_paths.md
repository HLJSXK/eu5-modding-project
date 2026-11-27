# PP upstream discovery in linked worktrees

Evidence: 2026-11-13 user build traceback from codex/engel-curves. The old
REPO_ROOT.parent default pointed inside .codex/worktrees instead of the main
checkout's sibling upstream. Prior validation with SOL_PP_ROOT hid the bug.

- scripts/gen_sol_pp_compat.py resolves SOL_PP_ROOT first, then the current
  checkout's sibling upstream, then the main checkout's sibling upstream.
- For linked worktrees, read .git's gitdir and its commondir link (absolute or
  relative); only infer a main checkout from a conventional common .git directory.
- Keep explicit overrides authoritative even when missing; report the missing
  metadata with a SOL_PP_ROOT hint rather than silently switching dependencies.
- No hardcoded user path, global Git configuration change or duplicate clone is needed.
- Test without SOL_PP_ROOT as well as with it. Upstream localization/collision
  tests must use the resolved PP_ROOT, not reconstruct ROOT.parent paths or
  silently skip upstream checks in worktrees.
- Verification: six path-resolution tests plus eleven compatibility tests passed;
  gen_sol_chain.py --target all --check passed from the real Engel worktree with
  SOL_PP_ROOT unset. Project overview needs no feature update for this path bug fix.
