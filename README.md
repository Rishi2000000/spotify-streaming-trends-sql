# Spotify Audio Features & Streaming Trends SQL

> **Live Interactive Dashboard:** [https://rishikumar-sudo.github.io/demos/spotify-streaming-trends-sql/](https://rishikumar-sudo.github.io/demos/spotify-streaming-trends-sql/)

Normalized SQL schema and Python audio-feature profiling across **9,161 tracks** and **2,890 primary artists**, including milli-dB loudness scale remediation (`avg_loudness = -6.14 dB`).

## Key Findings
- **Catalog Audio Profile:** Mean danceability **0.674**, energy **0.636**, valence **0.486**.
- **Mood Segmentation:** Window-function SQL (`sql/spotify_analytics_queries.sql`) segments tracks into 4 playlist quadrants and identifies peak high-energy workout tracks.

## Run Locally
```bash
pip install -r requirements.txt
python src/spotify_analysis.py
```
