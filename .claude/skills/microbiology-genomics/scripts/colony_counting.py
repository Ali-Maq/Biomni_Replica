#!/usr/bin/env python3
"""Colony counting from plate images. GPU via Cellpose service."""
import argparse
import json
import sys
import time
import requests


def main():
    parser = argparse.ArgumentParser(description="Colony counting")
    parser.add_argument("--image", required=True, help="Plate image path")
    parser.add_argument("--model", default="cyto2", choices=["cyto", "cyto2", "nuclei"])
    parser.add_argument("--min-size", type=int, default=15, help="Min colony diameter (px)")
    parser.add_argument("--service-url", default="http://localhost:8080/segment")
    args = parser.parse_args()

    t0 = time.time()

    # Try GPU service first
    try:
        response = requests.post(args.service_url, json={
            "image_path": args.image, "model_type": args.model,
            "diameter": args.min_size * 2,
        }, timeout=120)
        if response.status_code == 200:
            seg_result = response.json()
            print(json.dumps({
                "status": "success", "source": "gpu_service",
                "colonies": seg_result.get("cells_detected", 0),
                "image": args.image,
                "elapsed_seconds": round(time.time() - t0, 1),
            }, indent=2))
            return
    except Exception:
        pass

    # CPU fallback with scikit-image
    print("GPU service unavailable, using scikit-image", file=sys.stderr)
    from skimage import io, filters, measure, morphology
    import numpy as np

    img = io.imread(args.image)
    if img.ndim == 3:
        gray = np.mean(img[:, :, :3], axis=2)
    else:
        gray = img.astype(float)

    thresh = filters.threshold_otsu(gray)
    binary = gray < thresh
    cleaned = morphology.remove_small_objects(binary, min_size=args.min_size ** 2)
    labeled = measure.label(cleaned)
    props = measure.regionprops(labeled)

    areas = [p.area for p in props]
    diameters = [2 * np.sqrt(a / np.pi) for a in areas]

    elapsed = time.time() - t0
    result = {
        "status": "success",
        "source": "scikit-image (CPU)",
        "colonies": len(props),
        "mean_diameter_px": round(float(np.mean(diameters)), 1) if diameters else 0,
        "std_diameter_px": round(float(np.std(diameters)), 1) if diameters else 0,
        "total_area_px2": int(sum(areas)),
        "image": args.image,
        "elapsed_seconds": round(elapsed, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
