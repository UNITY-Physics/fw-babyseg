#!/usr/local/bin/python3.11
import os
import json
import subprocess
import pathlib
import babyseg
import katy
import logging
import traceback

INPUT_DIR = pathlib.Path("/flywheel/v0/input")
OUTPUT_DIR = pathlib.Path("/flywheel/v0/output")

def main():

    # ------------------------------------------------------------------
    # 1. Load Flywheel gear config
    # ------------------------------------------------------------------
    config_file = pathlib.Path("/flywheel/v0/config.json")
    if not config_file.exists():
        raise RuntimeError("No config.json found in /flywheel/v0")

    with open(config_file, "r") as f:
        config = json.load(f)

    # ------------------------------------------------------------------
    # 2. Identify all input images
    # ------------------------------------------------------------------
    images = sorted([str(p) for p in INPUT_DIR.glob("**/*.nii*")])
    if not images:
        raise RuntimeError("No NIfTI images found in /flywheel/v0/input")

    print(f"Found {images} input images.")
    # ------------------------------------------------------------------
    # 3. Prepare BabySeg arguments
    # ------------------------------------------------------------------
    out_seg = str(OUTPUT_DIR / "segmentation.nii.gz")
    out_prob = str(OUTPUT_DIR / "probability.nii.gz")
    out_lead = str(OUTPUT_DIR / "lead.nii.gz")

    args = {
        "images": images,
        "out_seg": out_seg,
        "out_prob": out_prob, 
        "out_lead": out_lead,
        "config": "/babyseg/config/babyseg.v1.json",
        "checkpoint": "/babyseg/checkpoints/babyseg.v1.pt"
    }

        # "config": config.get("config_json"),
        # "checkpoint": config.get("checkpoint_pt"),
        # "threads": config.get("threads", 4),
        # "device": "cuda" if config.get("use_gpu", False) else "cpu",
        # "out_prob": out_prob if config.get("save_prob", False) else None,
        # "out_lead": out_lead if config.get("save_lead", False) else None,
    # ------------------------------------------------------------------
    # 4. Ensure output directory exists
    # ------------------------------------------------------------------
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # 5. Call BabySeg
    # ------------------------------------------------------------------
    logging.info(f"Running BabySeg with args: {args}")

    # BabySeg exposes segment() as babyseg.eval.segment()
    try:
        babyseg.eval.segment(**args)
    except Exception:
        traceback.print_exc()
        raise RuntimeError("BabySeg execution failed")

    logging.info("BabySeg segmentation complete.")

if __name__ == "__main__":
    main()
