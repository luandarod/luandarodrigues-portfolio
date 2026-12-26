# Luanda Rodrigues Portfolio

Bilingual data portfolio built with **Astro** and deployed on **Vercel**.

- Live site: https://luandarodrigues-portfolio.vercel.app/
- GitHub profile: https://github.com/luandarod
- Languages: English at `/` and Portuguese at `/pt/`

## Highlights

- Health analytics, BI, SQL, cloud analytics and machine learning cases
- Live project pages and interactive analytical products
- English and Portuguese content
- Contact form routed through the Vercel API

## Run locally

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
npm run preview
```

## Deploy

This repository is connected to Vercel. A push to `main` builds and deploys to production; the Astro defaults apply.

## Main structure

- `src/data/homeContent.ts`: bilingual portfolio content and project links
- `src/components/PortfolioHome.astro`: main portfolio interface
- `src/pages/`: English and Portuguese routes
- `public/dashboards/`: published analytical dashboards
- `public/dashboards/comum/`: stylesheet and helpers shared by every dashboard
- `pipelines/fila-oncologia/`: extraction and build for the oncology waiting-time panel
- `.github/workflows/`: tests on every push, monthly data refresh
- `api/contact.js`: contact-form endpoint

## Data pipelines

The oncology waiting-time panel is not a snapshot. A monthly GitHub Actions job
queries TabNet/DATASUS directly, rebuilds the published figures and commits them,
so the dashboard reflects the source rather than the day it was written.

Three guards run before anything is published:

- `pytest` on the parsing and on the arithmetic the panel shows, against fixtures
  that each capture a real quirk of the DATASUS response
- a structural check on the extracted tables, which fails on renamed time bands
  instead of silently reporting zero
- a comparison against the previous run, which blocks implausible swings

A scheduled run that fails opens an issue in this repository.

```bash
python -m pytest pipelines          # the whole suite, under a second
python pipelines/fila-oncologia/extrair_oncologia.py
python pipelines/fila-oncologia/construir_fila.py
```

The measles vaccination atlas follows the same design in its own repository:
[atlas-vacinacao-sarampo-brasil](https://github.com/luandarod/atlas-vacinacao-sarampo-brasil).
