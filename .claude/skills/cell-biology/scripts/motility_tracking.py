#!/usr/bin/env python3
"""Cell motility tracking — speed, directionality, MSD analysis."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Cell motility tracking")
    parser.add_argument("--input", required=True, help="Tracks CSV (track_id, x, y, t)")
    parser.add_argument("--pixel-size", type=float, default=0.65, help="um/pixel")
    parser.add_argument("--time-interval", type=float, default=5, help="Minutes between frames")
    args = parser.parse_args()

    t0 = time.time()

    import numpy as np
    import pandas as pd

    df = pd.read_csv(args.input)
    def _find_col(df, candidates, fallback_idx=None):
        for c in df.columns:
            if c.lower() in candidates:
                return c
        if fallback_idx is not None and fallback_idx < len(df.columns):
            return df.columns[fallback_idx]
        return df.columns[0]

    id_matches = [c for c in df.columns if "track" in c.lower() or "id" in c.lower()]
    if id_matches:
        id_col = id_matches[0]
    else:
        df["_track_id"] = 0  # single track
        id_col = "_track_id"
    x_col = _find_col(df, ["x", "x_pos", "position_x"], 1)
    y_col = _find_col(df, ["y", "y_pos", "position_y"], 2)
    t_col = _find_col(df, ["t", "frame", "time", "timepoint"], 0)

    # Convert to physical units
    df["x_um"] = df[x_col] * args.pixel_size
    df["y_um"] = df[y_col] * args.pixel_size
    df["t_min"] = df[t_col] * args.time_interval

    tracks = df.groupby(id_col)
    n_tracks = len(tracks)
    print(f"Analyzing {n_tracks} tracks", file=sys.stderr)

    track_stats = []
    all_speeds = []
    all_displacements = []

    for track_id, track in tracks:
        track = track.sort_values(t_col)
        x = track["x_um"].values
        y = track["y_um"].values

        # Step displacements
        dx = np.diff(x)
        dy = np.diff(y)
        step_lengths = np.sqrt(dx**2 + dy**2)
        speeds = step_lengths / args.time_interval  # um/min

        # Net displacement
        net_disp = np.sqrt((x[-1] - x[0])**2 + (y[-1] - y[0])**2)
        total_path = np.sum(step_lengths)
        directionality = net_disp / max(total_path, 1e-10)

        # MSD for this track
        msd_values = []
        for tau in range(1, min(len(x), 20)):
            disps = (x[tau:] - x[:-tau])**2 + (y[tau:] - y[:-tau])**2
            msd_values.append(float(np.mean(disps)))

        track_stats.append({
            "track_id": str(track_id),
            "n_points": len(track),
            "mean_speed": round(float(np.mean(speeds)), 3),
            "max_speed": round(float(np.max(speeds)), 3),
            "net_displacement": round(float(net_disp), 2),
            "total_path": round(float(total_path), 2),
            "directionality": round(float(directionality), 4),
        })
        all_speeds.extend(speeds.tolist())

    # Population statistics
    speeds_arr = np.array(all_speeds)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_tracks": n_tracks,
        "pixel_size_um": args.pixel_size,
        "time_interval_min": args.time_interval,
        "population_stats": {
            "mean_speed_um_min": round(float(np.mean(speeds_arr)), 3),
            "median_speed_um_min": round(float(np.median(speeds_arr)), 3),
            "std_speed": round(float(np.std(speeds_arr)), 3),
            "mean_directionality": round(float(np.mean([t["directionality"] for t in track_stats])), 4),
        },
        "tracks": track_stats[:10],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
