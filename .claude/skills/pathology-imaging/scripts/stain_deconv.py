#!/usr/bin/env python3
"""Stain deconvolution for histology images. Separates H&E, IHC stains."""
import argparse
import json
import sys
import time


def main():
    parser = argparse.ArgumentParser(description="Stain deconvolution")
    parser.add_argument("--image", required=True, help="Histology image (TIFF, PNG, JPG)")
    parser.add_argument("--stain", default="he", choices=["he", "hdab", "aec", "custom"])
    parser.add_argument("--output-dir", default=None, help="Save separated channels")
    parser.add_argument("--quantify", action="store_true", help="Quantify stain intensity")
    args = parser.parse_args()

    t0 = time.time()

    from skimage import io, color
    import numpy as np

    img = io.imread(args.image)
    if img.ndim != 3 or img.shape[2] < 3:
        print(json.dumps({"status": "error", "message": "RGB image required"}))
        sys.exit(1)

    img_rgb = img[:, :, :3]

    if args.stain == "he":
        deconv = color.separate_stains(img_rgb, color.hematoxylin_eosin_dag)
        channel_names = ["hematoxylin", "eosin", "residual"]
    elif args.stain == "hdab":
        deconv = color.separate_stains(img_rgb, color.hdx_from_rgb)
        channel_names = ["hematoxylin", "dab", "residual"]
    else:
        deconv = color.separate_stains(img_rgb, color.hematoxylin_eosin_dag)
        channel_names = ["channel_1", "channel_2", "residual"]

    channel_stats = {}
    for i, name in enumerate(channel_names):
        ch = deconv[:, :, i]
        channel_stats[name] = {
            "mean_intensity": round(float(np.mean(ch)), 4),
            "std_intensity": round(float(np.std(ch)), 4),
            "positive_fraction": round(float((ch > 0.1).sum() / ch.size), 4),
        }

    if args.output_dir:
        import os
        os.makedirs(args.output_dir, exist_ok=True)
        for i, name in enumerate(channel_names):
            ch_img = np.clip(deconv[:, :, i], 0, 1)
            io.imsave(os.path.join(args.output_dir, f"{name}.tiff"),
                      (ch_img * 255).astype(np.uint8))

    result = {
        "status": "success",
        "image_shape": list(img_rgb.shape),
        "stain_type": args.stain,
        "channels": channel_names,
        "channel_stats": channel_stats,
        "output_dir": args.output_dir,
        "elapsed_seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
