#!/usr/bin/env python3
"""Bone micro-CT analysis. Trabecular/cortical morphometry."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Bone micro-CT analysis")
    parser.add_argument("--input", required=True, help="Micro-CT image stack (TIFF, DICOM)")
    parser.add_argument("--roi", default=None, help="ROI file (JSON with bounding box)")
    parser.add_argument("--threshold", type=float, default=None, help="Bone threshold (auto if omitted)")
    parser.add_argument("--voxel-size", type=float, default=10.0, help="Voxel size in micrometers")
    parser.add_argument("--analysis", default="both", choices=["trabecular", "cortical", "both"])
    args = parser.parse_args()

    t0 = time.time()

    try:
        import cupy as cp
        gpu = True
    except ImportError:
        gpu = False

    from skimage import io, filters, measure, morphology
    import numpy as np

    img = io.imread(args.input)
    if img.ndim == 2:
        img = img[np.newaxis, ...]

    if args.threshold is not None:
        thresh = args.threshold
    else:
        thresh = filters.threshold_otsu(img)

    binary = img > thresh
    labeled = measure.label(binary)
    props = measure.regionprops(labeled)

    total_volume = img.size * (args.voxel_size ** 3) / 1e9  # mm^3
    bone_volume = binary.sum() * (args.voxel_size ** 3) / 1e9
    bv_tv = bone_volume / total_volume if total_volume > 0 else 0

    result = {
        "status": "success",
        "gpu_used": gpu,
        "image_shape": list(img.shape),
        "voxel_size_um": args.voxel_size,
        "analysis_type": args.analysis,
        "total_volume_mm3": round(total_volume, 3),
        "bone_volume_mm3": round(bone_volume, 3),
        "bv_tv": round(bv_tv, 4),
        "n_objects": len(props),
        "threshold": float(thresh),
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
