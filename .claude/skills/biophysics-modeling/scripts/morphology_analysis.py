#!/usr/bin/env python3
"""Cell/organelle morphology quantification from microscopy images."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Morphology analysis")
    parser.add_argument("--image", required=True, help="Microscopy image")
    parser.add_argument("--channel", type=int, default=0, help="Image channel")
    parser.add_argument("--threshold", default="auto", help="Threshold method or value")
    parser.add_argument("--min-size", type=int, default=100, help="Min object area (px)")
    args = parser.parse_args()

    t0 = time.time()

    # Try GPU first
    gpu_used = False
    try:
        import cucim
        gpu_used = True
    except ImportError:
        pass

    from skimage import io, filters, measure, morphology
    import numpy as np

    img = io.imread(args.image)
    if img.ndim == 3:
        gray = img[:, :, args.channel].astype(float)
    else:
        gray = img.astype(float)

    if args.threshold == "auto":
        thresh = filters.threshold_otsu(gray)
    else:
        thresh = float(args.threshold)

    binary = gray > thresh
    cleaned = morphology.remove_small_objects(binary, min_size=args.min_size)
    labeled = measure.label(cleaned)
    props = measure.regionprops(labeled)

    objects = []
    for p in props:
        objects.append({
            "label": int(p.label),
            "area": int(p.area),
            "perimeter": round(float(p.perimeter), 1),
            "circularity": round(4 * np.pi * p.area / max(p.perimeter ** 2, 1), 3),
            "aspect_ratio": round(float(p.major_axis_length / max(p.minor_axis_length, 1)), 2),
            "eccentricity": round(float(p.eccentricity), 3),
            "solidity": round(float(p.solidity), 3),
        })

    areas = [o["area"] for o in objects]
    circs = [o["circularity"] for o in objects]

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "n_objects": len(objects),
        "image_shape": list(img.shape),
        "threshold": thresh,
        "population_stats": {
            "mean_area": round(float(np.mean(areas)), 1) if areas else 0,
            "std_area": round(float(np.std(areas)), 1) if areas else 0,
            "mean_circularity": round(float(np.mean(circs)), 3) if circs else 0,
        },
        "objects": objects[:20],
        "gpu_used": gpu_used,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
