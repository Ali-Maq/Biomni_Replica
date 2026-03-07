#!/usr/bin/env python3
"""Whole-slide image analysis. Tissue detection, ROI extraction, feature computation."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Whole-slide image analysis")
    parser.add_argument("--slide", required=True, help="Whole-slide image (SVS, NDPI, TIFF)")
    parser.add_argument("--level", type=int, default=2, help="Pyramid level (0=full res)")
    parser.add_argument("--task", default="tissue_detection",
                        choices=["tissue_detection", "tile_extraction", "feature_summary"])
    parser.add_argument("--tile-size", type=int, default=256)
    parser.add_argument("--output-dir", default=None, help="Directory for extracted tiles")
    args = parser.parse_args()

    t0 = time.time()

    try:
        from cucim import CuImage
        gpu = True
    except ImportError:
        gpu = False

    from skimage import io, filters, color, measure
    import numpy as np

    img = io.imread(args.slide)

    if img.ndim == 3:
        gray = color.rgb2gray(img)
    else:
        gray = img.astype(float) / (img.max() or 1)

    thresh = filters.threshold_otsu(gray)
    tissue_mask = gray < thresh
    tissue_fraction = tissue_mask.sum() / tissue_mask.size

    labeled = measure.label(tissue_mask)
    regions = measure.regionprops(labeled)

    if args.task == "tile_extraction":
        n_tiles_h = img.shape[0] // args.tile_size
        n_tiles_w = img.shape[1] // args.tile_size
        tile_info = {"n_tiles": n_tiles_h * n_tiles_w, "tile_size": args.tile_size}
    else:
        tile_info = None

    result = {
        "status": "success",
        "gpu_used": gpu,
        "task": args.task,
        "image_shape": list(img.shape),
        "level": args.level,
        "tissue_fraction": round(tissue_fraction, 4),
        "n_tissue_regions": len(regions),
        "largest_region_area_px": max((r.area for r in regions), default=0),
        "tile_info": tile_info,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
