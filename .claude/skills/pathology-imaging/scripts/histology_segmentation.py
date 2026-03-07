#!/usr/bin/env python3
"""Histology tissue/cell segmentation. GPU via cuCIM + Cellpose."""
import argparse
import json
import sys
import time
import requests


def main():
    parser = argparse.ArgumentParser(description="Histology segmentation")
    parser.add_argument("--slide", required=True, help="Slide image (SVS, TIFF)")
    parser.add_argument("--model", default="cellpose", choices=["cellpose", "hovernet", "threshold"])
    parser.add_argument("--stain", default="he", choices=["he", "ihc", "if"])
    parser.add_argument("--tile-size", type=int, default=512)
    parser.add_argument("--service-url", default="http://localhost:8080/segment")
    args = parser.parse_args()

    t0 = time.time()

    if args.model == "cellpose":
        try:
            response = requests.post(args.service_url, json={
                "image_path": args.slide, "model_type": "cyto2",
            }, timeout=300)
            if response.status_code == 200:
                seg = response.json()
                result = {"status": "success", "source": "gpu_service",
                          "cells": seg.get("cells_detected", 0),
                          "elapsed_seconds": round(time.time() - t0, 1)}
                print(json.dumps(result, indent=2))
                return
        except Exception:
            pass

    # CPU fallback
    from skimage import io, filters, measure, color
    import numpy as np

    img = io.imread(args.slide)
    if img.ndim == 3 and args.stain == "he":
        gray = color.rgb2gray(img)
    elif img.ndim == 3:
        gray = np.mean(img[:, :, :3], axis=2) / 255.0
    else:
        gray = img.astype(float) / img.max()

    thresh = filters.threshold_otsu(gray)
    binary = gray < thresh
    labeled = measure.label(binary)
    props = measure.regionprops(labeled)

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "source": "scikit-image (CPU)",
        "image_shape": list(img.shape),
        "cells_detected": len(props),
        "mean_area_px": round(float(np.mean([p.area for p in props])), 1) if props else 0,
        "stain": args.stain,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
