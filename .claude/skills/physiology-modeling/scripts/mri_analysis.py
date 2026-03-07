#!/usr/bin/env python3
"""MRI image analysis. Brain segmentation, volumetrics, tissue classification."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="MRI analysis")
    parser.add_argument("--input", required=True, help="NIfTI image (.nii, .nii.gz)")
    parser.add_argument("--task", default="segmentation",
                        choices=["segmentation", "volumetrics", "intensity_stats"])
    parser.add_argument("--atlas", default=None, help="Atlas file for region labeling")
    args = parser.parse_args()

    t0 = time.time()

    import numpy as np

    try:
        import nibabel as nib
        img = nib.load(args.input)
        data = img.get_fdata()
        voxel_sizes = img.header.get_zooms()[:3]
    except ImportError:
        from skimage import io
        data = io.imread(args.input)
        voxel_sizes = (1.0, 1.0, 1.0)

    voxel_vol_mm3 = float(np.prod(voxel_sizes))

    if args.task == "segmentation":
        from skimage import filters
        thresh = filters.threshold_otsu(data[data > 0]) if data.max() > 0 else 0
        brain_mask = data > thresh
        brain_volume_ml = brain_mask.sum() * voxel_vol_mm3 / 1000.0

        result_data = {
            "brain_volume_ml": round(brain_volume_ml, 1),
            "brain_voxels": int(brain_mask.sum()),
            "threshold": round(float(thresh), 2),
        }
    elif args.task == "volumetrics":
        nonzero = data[data > 0]
        percentiles = np.percentile(nonzero, [25, 50, 75]) if len(nonzero) > 0 else [0, 0, 0]
        result_data = {
            "total_voxels": int(data.size),
            "nonzero_voxels": int(len(nonzero)),
            "volume_ml": round(len(nonzero) * voxel_vol_mm3 / 1000.0, 1),
            "intensity_p25": round(float(percentiles[0]), 2),
            "intensity_p50": round(float(percentiles[1]), 2),
            "intensity_p75": round(float(percentiles[2]), 2),
        }
    else:
        result_data = {
            "mean": round(float(data.mean()), 2),
            "std": round(float(data.std()), 2),
            "min": round(float(data.min()), 2),
            "max": round(float(data.max()), 2),
        }

    result = {
        "status": "success",
        "task": args.task,
        "image_shape": list(data.shape),
        "voxel_sizes_mm": [round(v, 3) for v in voxel_sizes],
        **result_data,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
