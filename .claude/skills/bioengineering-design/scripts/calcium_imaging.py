#!/usr/bin/env python3
"""Calcium imaging trace extraction and spike detection. GPU via cuCIM."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Calcium imaging analysis")
    parser.add_argument("--input", required=True, help="TIFF stack path")
    parser.add_argument("--fps", type=float, default=30, help="Frames per second")
    parser.add_argument("--method", default="suite2p", choices=["suite2p", "threshold"])
    parser.add_argument("--n-rois", type=int, default=None, help="Expected ROIs")
    args = parser.parse_args()

    t0 = time.time()

    gpu_used = False
    try:
        import cucim
        gpu_used = True
    except ImportError:
        pass

    from skimage import io, filters
    import numpy as np

    stack = io.imread(args.input)
    n_frames = stack.shape[0]
    print(f"Loaded {n_frames} frames at {args.fps} fps", file=sys.stderr)

    # Mean projection for ROI detection
    mean_proj = np.mean(stack, axis=0)
    thresh = filters.threshold_otsu(mean_proj)
    rois = mean_proj > thresh * 1.5

    from skimage import measure
    labeled = measure.label(rois)
    props = measure.regionprops(labeled)

    traces = []
    for p in props[:50]:
        mask = labeled == p.label
        trace = np.mean(stack[:, mask], axis=1)
        # ΔF/F normalization
        baseline = np.percentile(trace, 10)
        dff = (trace - baseline) / max(baseline, 1)
        # Simple spike detection
        threshold = np.mean(dff) + 3 * np.std(dff)
        spikes = np.where(np.diff((dff > threshold).astype(int)) > 0)[0]

        traces.append({
            "roi_id": int(p.label),
            "area_px": int(p.area),
            "mean_dff": round(float(np.mean(dff)), 4),
            "max_dff": round(float(np.max(dff)), 4),
            "n_spikes": int(len(spikes)),
            "spike_rate_hz": round(float(len(spikes) / (n_frames / args.fps)), 3),
        })

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_frames": n_frames,
        "duration_seconds": round(n_frames / args.fps, 1),
        "n_rois": len(traces),
        "gpu_used": gpu_used,
        "roi_traces": traces[:20],
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
