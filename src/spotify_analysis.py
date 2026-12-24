"""Spotify Audio Features & Streaming Trends SQL Analytics.

Analyzes the 9,161-track Spotify cleaned dataset via SQLite CTEs/window functions
and Pandas audio-feature profiling (danceability, energy, loudness, valence).
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_XLSX = ROOT / "data" / "Spotify_cleaned_dataset.xlsx"
OUT_DIR = ROOT / "outputs"


def run_spotify_analysis() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_excel(DATA_XLSX)
    df.columns = [c.strip().lower() for c in df.columns]
    # Spotify dataset stores loudness in milli-dB (e.g. -5817 -> -5.82 dB)
    df["loudness"] = df["loudness"].apply(lambda x: x / 1000.0 if pd.notna(x) and x < -60 else x)
    df["primary_artist"] = df["artists"].astype(str).str.split(",").str[0].str.strip()
    df["mood_quadrant"] = df.apply(
        lambda r: (
            "High-Energy Party" if r["energy"] >= 0.65 and r["valence"] >= 0.55 else
            "Workout / Intense" if r["energy"] >= 0.65 else
            "Chill / Feel-Good" if r["valence"] >= 0.55 else
            "Acoustic / Melancholic"
        ),
        axis=1,
    )

    conn = sqlite3.connect(":memory:")
    df.to_sql("tracks", conn, index=False, if_exists="replace")

    by_mood = pd.read_sql_query(
        """
        SELECT
            mood_quadrant,
            COUNT(*) AS track_count,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS catalog_share_pct,
            ROUND(AVG(danceability), 3) AS avg_danceability,
            ROUND(AVG(energy), 3) AS avg_energy,
            ROUND(AVG(loudness), 2) AS avg_loudness_db
        FROM tracks
        GROUP BY mood_quadrant
        ORDER BY track_count DESC
        """,
        conn,
    )

    top_artists = pd.read_sql_query(
        """
        SELECT
            primary_artist AS artist,
            COUNT(*) AS catalog_tracks,
            ROUND(AVG(danceability), 3) AS avg_danceability,
            ROUND(AVG(energy), 3) AS avg_energy,
            ROUND(AVG(valence), 3) AS avg_valence
        FROM tracks
        WHERE primary_artist IS NOT NULL AND primary_artist != ''
        GROUP BY primary_artist
        HAVING COUNT(*) >= 10
        ORDER BY catalog_tracks DESC
        LIMIT 10
        """,
        conn,
    )

    fitness_picks = pd.read_sql_query(
        """
        SELECT title, primary_artist AS artist, ROUND(energy, 3) AS energy, ROUND(danceability, 3) AS danceability, ROUND(loudness, 2) AS loudness
        FROM tracks
        WHERE energy > 0.85 AND danceability > 0.72 AND loudness > -5.5
        ORDER BY energy DESC, danceability DESC
        LIMIT 8
        """,
        conn,
    )

    summary = {
        "total_tracks": int(len(df)),
        "unique_primary_artists": int(df["primary_artist"].nunique()),
        "avg_danceability": round(float(df["danceability"].mean()), 3),
        "avg_energy": round(float(df["energy"].mean()), 3),
        "avg_valence": round(float(df["valence"].mean()), 3),
        "avg_loudness_db": round(float(df["loudness"].mean()), 2),
        "by_mood": by_mood.to_dict(orient="records"),
        "top_artists": top_artists.to_dict(orient="records"),
        "fitness_picks": fitness_picks.to_dict(orient="records"),
    }
    (OUT_DIR / "spotify_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    conn.close()
    return summary


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in run_spotify_analysis().items() if not isinstance(v, list)}, indent=2))
