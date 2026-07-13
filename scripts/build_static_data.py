"""Precompute compact static monthly and annual cell series from the real Zarr store."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import xarray as xr
from dask import compute


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "01 Demo Project" / "example data" / "zarr output" / "acf_basin_tavg_example_gcm_timeseries.zarr"
OUTPUT = ROOT / "public" / "data"
SPATIAL_COARSEN_FACTOR = 5


def edges(values: np.ndarray) -> np.ndarray:
    result = np.empty(values.size + 1)
    result[1:-1] = (values[:-1] + values[1:]) / 2
    result[0] = values[0] - (values[1] - values[0]) / 2
    result[-1] = values[-1] + (values[-1] - values[-2]) / 2
    return result


def main() -> None:
    if not SOURCE.is_dir():
        raise FileNotFoundError(f"Source Zarr store not found: {SOURCE}")
    ds = xr.open_zarr(SOURCE, consolidated=True, chunks="auto")
    source_tavg = ds["tavg"]
    tavg = source_tavg.coarsen(
        lat=SPATIAL_COARSEN_FACTOR,
        lon=SPATIAL_COARSEN_FACTOR,
        boundary="trim",
    ).mean(skipna=True)
    valid, means, monthly, annual = compute(
        tavg.notnull().any("time"), tavg.mean("time", skipna=True),
        tavg.resample(time="MS").mean(skipna=True), tavg.resample(time="YS").mean(skipna=True),
    )
    mask = np.asarray(valid.values, dtype=bool)
    mean_values = np.asarray(means.values, dtype=float)
    monthly_values = np.asarray(monthly.values, dtype="<f4")
    annual_values = np.asarray(annual.values, dtype="<f4")
    lat = np.asarray(tavg.lat.values, dtype=float); lon = np.asarray(tavg.lon.values, dtype=float)
    lat_edges = edges(lat); lon_edges = edges(lon)
    cells = []
    records: list[np.ndarray] = []
    shard_size = 128
    shard_dir = OUTPUT / "shards"; shard_dir.mkdir(parents=True, exist_ok=True)
    for old_shard in shard_dir.glob("shard_*.bin"):
        old_shard.unlink()
    for i, j in zip(*np.where(mask & np.isfinite(mean_values))):
        identifier = f"lat_{i:03d}_lon_{j:03d}"
        south, north = sorted((float(lat_edges[i]), float(lat_edges[i + 1])))
        west, east = sorted((float(lon_edges[j]), float(lon_edges[j + 1])))
        record_number = len(cells)
        cells.append({"cell_id": identifier, "lat_index": int(i), "lon_index": int(j),
            "latitude": float(lat[i]), "longitude": float(lon[j]), "west": west, "south": south,
            "east": east, "north": north, "representative_temperature": float(mean_values[i, j]),
            "data_shard": record_number // shard_size, "data_index": record_number % shard_size})
        combined = np.concatenate((monthly_values[:, i, j], annual_values[:, i, j])).astype("<f4", copy=False)
        records.append(combined)
    for start in range(0, len(records), shard_size):
        shard_number = start // shard_size
        np.concatenate(records[start:start + shard_size]).astype("<f4", copy=False).tofile(shard_dir / f"shard_{shard_number:03d}.bin")
    metadata = {"title": "Example Temperature Data for ACF River Basin (GA, USA)",
        "source": "Example Temperature Data for ACF River Basin (GA, USA)", "variable_name": "tavg",
        "variable_long_name": tavg.attrs.get("long_name", "Mean air temperature"), "units": tavg.attrs.get("units", "degree_Celsius"),
        "time_start": str(ds.time.values[0])[:10], "time_end": str(ds.time.values[-1])[:10], "time_step_count": int(ds.time.size),
        "latitude_count": int(lat.size), "longitude_count": int(lon.size), "available_cell_count": len(cells),
        "latitude_range": [float(lat.min()), float(lat.max())], "longitude_range": [float(lon.min()), float(lon.max())],
        "grid_spacing": {"latitude": abs(float(np.median(np.diff(lat)))), "longitude": abs(float(np.median(np.diff(lon)))), "regular": True},
        "spatial_aggregation": {"method": "mean", "latitude_factor": SPATIAL_COARSEN_FACTOR,
            "longitude_factor": SPATIAL_COARSEN_FACTOR, "boundary": "trim"}}
    manifest = {"metadata": metadata, "cells": cells,
        "monthly_dates": [str(value)[:10] for value in monthly.time.values],
        "annual_dates": [str(value)[:10] for value in annual.time.values]}
    (OUTPUT / "manifest.json").write_text(json.dumps(manifest, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(cells):,} cells in {(len(cells) + shard_size - 1) // shard_size} shards, {monthly.time.size} monthly steps, and {annual.time.size} annual steps to {OUTPUT}")
    ds.close()


if __name__ == "__main__":
    main()
