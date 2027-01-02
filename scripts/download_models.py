"""Download Nutrify model weights (and optionally USDA raw data) from Hugging Face.

Models and raw data live on Hugging Face, not GitHub, so cloning stays fast:
    https://huggingface.co/PaingLinHtike/nutrify-models

Usage:
    pip install huggingface_hub
    python scripts/download_models.py                    # runtime models
    python scripts/download_models.py --include-source   # + .pt checkpoint
    python scripts/download_models.py --include-raw      # + USDA raw CSVs
"""

import argparse
import hashlib
import sys
from pathlib import Path

REPO_ID = "PaingLinHtike/nutrify-models"
ROOT = Path(__file__).resolve().parent.parent

# Runtime files the app loads. The .pt checkpoint is NOT loaded for
# prediction (source for retraining/re-export only), so it is optional.
RUNTIME_FILES = [
    "model/food_or_not_food_detector_v2.keras",
    "model/food-100-version.keras",
    "model/realtime_food_recognition_100_foods.onnx",
    "model/realtime_food_recognition_100_foods_classes.txt",
]
SOURCE_FILES = ["model/realtime_food_recognition_100_foods.pt"]
RAW_PATTERNS = ["data_exploration/data/**"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-source", action="store_true",
                        help="also download the .pt source checkpoint")
    parser.add_argument("--include-raw", action="store_true",
                        help="also download the USDA raw CSV data")
    args = parser.parse_args()

    try:
        from huggingface_hub import hf_hub_download, snapshot_download
    except ImportError:
        print("huggingface_hub is not installed. Run: pip install huggingface_hub")
        return 1

    files = list(RUNTIME_FILES)
    if args.include_source:
        files += SOURCE_FILES
    for name in files:
        path = hf_hub_download(repo_id=REPO_ID, filename=name, local_dir=ROOT)
        print(f"downloaded {name}  sha256={sha256(Path(path))[:16]}...")

    if args.include_raw:
        snapshot_download(repo_id=REPO_ID, allow_patterns=RAW_PATTERNS,
                          local_dir=ROOT)
        print("downloaded USDA raw data into data_exploration/data/")

    print("Done. Models are in model/ — you can start the app now.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
