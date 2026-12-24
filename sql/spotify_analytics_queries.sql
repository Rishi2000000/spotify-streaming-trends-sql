-- Clean normalized & analytical SQL queries for Spotify Streaming Trends
-- Note: loudness normalized to dB scale (raw values < -60 scaled by /1000)

-- 1. Catalog distribution across Audio Mood Quadrants
SELECT
    mood_quadrant,
    COUNT(*) AS track_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS catalog_share_pct,
    ROUND(AVG(danceability), 3) AS avg_danceability,
    ROUND(AVG(energy), 3) AS avg_energy,
    ROUND(AVG(loudness), 2) AS avg_loudness_db
FROM tracks
GROUP BY mood_quadrant
ORDER BY track_count DESC;

-- 2. Top Artists by Catalog Volume & Average Audio Profile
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
LIMIT 10;

-- 3. High-Energy Workout & Fitness Recommendations
SELECT
    title,
    primary_artist AS artist,
    ROUND(energy, 3) AS energy,
    ROUND(danceability, 3) AS danceability,
    ROUND(loudness, 2) AS loudness_db
FROM tracks
WHERE energy > 0.85
  AND danceability > 0.72
  AND loudness > -5.5
ORDER BY energy DESC, danceability DESC
LIMIT 10;
