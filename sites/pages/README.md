# SOL GitHub Pages (`sites/pages/`)

Static portal for **Standard of Living (SOL)** deployed to GitHub Pages at:

`https://hljsxk.github.io/eu5-modding-project/`

## Structure

- `modules.json`: Declarative site metadata, headline metrics, and module registry (`live` vs `planned`).
- `src/shell.css`: Shared sticky navigation bar injected into both the portal homepage and sub-module pages.
- `src/portal.css`: Portal homepage styling aligned with `sites/engel-explorer`'s editorial palette.
- `src/engel-query.js`: Progressive query/hash population selector (`?pop=burghers&x=2`) injected into the deployed `engel/` copy without altering `sites/engel-explorer/dist/`.
- `build.cjs`: Zero-dependency Node.js static site builder writing to `sites/pages/dist/` (gitignored).
- `test.cjs`: Automated build, link integrity, data parity, and interactive VM tests.

## Local Build & Test

```powershell
node sites/engel-explorer/sync-data.cjs
node --test sites/engel-explorer/test.cjs
node sites/pages/build.cjs
node --test sites/pages/test.cjs
```

Preview locally:

```powershell
python -m http.server 8080 --directory sites/pages/dist
```

Then open `http://127.0.0.1:8080/`.

## Adding a New Detail Module

1. Create the module under `sites/<module-name>/` (keeping its own data sync and offline tests if applicable).
2. Update `sites/pages/modules.json` to mark the module `"status": "live"` with `"path": "<slug>/"` and `"navLabel"`.
3. Copy/assemble the module into `path.join(outDir, '<slug>')` in `sites/pages/build.cjs` and inject `renderTopbar(config, { rootPrefix: '../', activeId: '<id>' })`.
4. Add verification checks in `sites/pages/test.cjs`.

## GitHub Pages Repository Setting

In GitHub repository **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**. Pushing to `main` or `beta` (or running the workflow manually via `workflow_dispatch`) deploys automatically via `.github/workflows/pages.yml`.
