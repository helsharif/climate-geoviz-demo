---
title: Climate GeoViz Demo
emoji: 🌎
colorFrom: blue
colorTo: green
sdk: static
app_file: dist/index.html
fullWidth: true
header: mini
short_description: Interactive ACF River Basin temperature globe
---

![Climate GeoViz interactive demo](visual%20aids/demo_03.png)

# Climate GeoViz Demo

A fully static, portfolio-ready climate visualization built with React, TypeScript, CesiumJS, and Plotly. It displays spatially averaged climate data over a global 3D basemap and loads compact monthly or annual temperature histories from small binary shards when a reviewer selects a cell.

**Live demo:** https://helsharif.github.io/climate-geoviz-demo/

## Why this edition is static

This edition is designed for free Hugging Face Static Spaces. Xarray and Dask precompute the source Zarr data into a compact manifest plus one small binary file per valid cell. The deployed browser never downloads the full climate cube and requires no Python server, token, database, or paid compute.

The source data covers 1981–2100. Monthly and annual means are available; the server-backed daily view is intentionally omitted to keep the public static deployment lightweight.

## Build locally

```powershell
conda run -n jvbc_env001 python scripts\build_static_data.py
npm install
npm run dev
```

Production verification and deployment artifact generation:

```powershell
npm run build
npm run preview
```

The checked-in `dist` directory is intentional: free Static Space hosting serves this locally verified bundle directly, avoiding paid remote build credits.

The preprocessing script reads the Zarr store from the sibling `01 Demo Project` folder, spatially averages each 5 x 5 block of source cells (producing an approximately 0.20833-degree grid), and writes generated assets to `public/data`. Incomplete blocks at the outer grid boundaries are trimmed. Each shard contains 128 fixed-size little-endian Float32 cell records, with monthly values followed by annual values; dates, shard indexes, grid geometry, and aggregation metadata live in `public/data/manifest.json`.

## Technology

React · TypeScript · Vite · CesiumJS · Plotly.js · Xarray · Dask · Zarr · NumPy · Hugging Face Static Spaces
