# AGENTS.md

## Cursor Cloud specific instructions

### Project Overview

This is a TMS (Transport Management System) monorepo with three components:
- **Api/** — Python FastAPI backend (v2 is the active version, port 8001)
- **WebSite/** — React (CRA) admin panel (port 3000, proxied to API on 8001)
- **AppMovil/** — Flutter mobile app for drivers (optional; requires Flutter SDK)

### Running Services

**API v2 (required):**
```bash
cd Api && python3 -m uvicorn main_v2:app --reload --port 8001
```

**WebSite (required for admin panel):**
```bash
cd WebSite && npm start
```

The React dev server proxy is configured in `WebSite/package.json` to forward API requests to `http://localhost:8001`.

### Key Caveats

- Use `python3` not `python` — there is no `python` alias in this environment.
- Run `python3 generate_sample_data.py` in `Api/` to seed test data (users, vehicles, customers, orders) before first use. Data is stored in `Api/data/*.json`.
- The login API endpoint expects `{"username": "...", "password": "..."}` (not `usuario`). Test credentials: `admin` / `admin123`.
- There are no automated tests in this codebase (no test files exist).
- The `eslintConfig` in `WebSite/package.json` has an empty `extends: []` array and `DISABLE_ESLINT_PLUGIN=true` is set in `.env`, so ESLint is effectively disabled.
- The WebSite build uses Create React App (`react-scripts`), not Vite (despite some docs mentioning Vite).
- No external database is required — all persistence uses local JSON files in `Api/data/`.
- AppMovil (Flutter) is out of scope for cloud agent development unless Flutter SDK is installed.

### Commands Reference

| Action | Command |
|--------|---------|
| Install API deps | `cd Api && pip install -r requirements.txt` |
| Install WebSite deps | `cd WebSite && npm install` |
| Generate sample data | `cd Api && python3 generate_sample_data.py` |
| Start API v2 | `cd Api && python3 -m uvicorn main_v2:app --reload --port 8001` |
| Start WebSite | `cd WebSite && npm start` |
| Build WebSite | `cd WebSite && npm run build` |
| Run WebSite tests | `cd WebSite && CI=true npx react-scripts test --passWithNoTests` |
