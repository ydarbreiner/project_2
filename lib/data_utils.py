from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, Tuple

import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PRIMARY_DATASET = DATA_DIR / "Meteorite_Landings.csv"
FALLBACK_DATASET = DATA_DIR / "Meteorite_Landings.csv"
DATA_SOURCE_URL = "https://www.kaggle.com/datasets/nasa/meteorite-landings"
SAFE_PALETTE = [
    "#332288",
    "#88CCEE",
    "#44AA99",
    "#117733",
    "#999933",
    "#DDCC77",
    "#CC6677",
    "#882255",
    "#AA4499",
]


def _active_path() -> Path:
    return PRIMARY_DATASET if PRIMARY_DATASET.exists() else FALLBACK_DATASET


def _clean_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=lambda c: c.strip())
    rename_map = {"mass (g)": "mass_g", "GeoLocation": "geo_location"}
    df = df.rename(columns=rename_map)
    return df


@st.cache_data(show_spinner=False)
def load_meteorite_data() -> Tuple[pd.DataFrame, Path]:
    path = _active_path()
    df = pd.read_csv(path)
    df = _clean_columns(df)
    numeric_cols = ["mass_g", "reclat", "reclong"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df["mass_kg"] = df["mass_g"] / 1000
    df["log_mass"] = np.log10(df["mass_g"].where(df["mass_g"] > 0))
    df["fall"] = df["fall"].str.title()
    df["nametype"] = df["nametype"].str.title()
    df["recclass_group"] = df["recclass"].str.extract(r"([A-Za-z]+)", expand=False).fillna("Unknown")

    if "year" in df.columns:
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df["decade"] = (df["year"] // 10) * 10
    df["century"] = (df["year"] // 100) * 100

    df["hemisphere"] = np.where(df["reclat"] >= 0, "Northern", "Southern")
    df["fall_type"] = df["fall"].fillna("Unknown")
    df["mass_bucket"] = pd.cut(
        df["mass_kg"],
        bins=[0, 0.1, 1, 10, 100, 1000, 10000, df["mass_kg"].max()],
        labels=["<0.1 kg", "0.1-1 kg", "1-10 kg", "10-100 kg", "100-1000 kg", "1-10 tons", "10+ tons"],
        include_lowest=True,
    )
    return df, path


def filter_meteorites(
    df: pd.DataFrame,
    years: Tuple[int, int],
    fall_types: Iterable[str],
    recclasses: Iterable[str],
    mass_range: Tuple[float, float],
) -> pd.DataFrame:
    start, end = years
    mass_min, mass_max = mass_range
    mask = (df["year"] >= start) & (df["year"] <= end)
    mask &= df["mass_kg"].between(mass_min, mass_max, inclusive="both")
    if fall_types:
        mask &= df["fall_type"].isin(fall_types)
    if recclasses:
        mask &= df["recclass_group"].isin(recclasses)
    return df.loc[mask].copy()


def dataset_metadata(path: Path, df: pd.DataFrame) -> Dict[str, str]:
    updated = datetime.fromtimestamp(path.stat().st_mtime)
    return {
        "file_name": path.name,
        "rows": f"{len(df):,}",
        "last_refreshed": updated.strftime("%Y-%m-%d %H:%M"),
        "source_url": DATA_SOURCE_URL,
    }


def kpi_block(df: pd.DataFrame) -> Dict[str, float]:
    return {
        "Meteorites": float(len(df)),
        "Median Mass (kg)": float(df["mass_kg"].median()),
        "% Fell Events": float((df["fall_type"] == "Fell").mean() * 100),
        "Class Count": float(df["recclass_group"].nunique()),
    }


def chart_palette() -> Iterable[str]:
    return SAFE_PALETTE
