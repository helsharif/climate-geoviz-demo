"""Create or update the free public Hugging Face Static Space."""
from __future__ import annotations

import os
from pathlib import Path

from huggingface_hub import HfApi


ROOT = Path(__file__).resolve().parents[1]
REPO_ID = "helsharif/climate-geoviz-demo"


def main() -> None:
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN is not set")
    api = HfApi(token=token)
    url = api.create_repo(
        repo_id=REPO_ID, repo_type="space", space_sdk="static",
        private=False, exist_ok=True,
    )
    print(f"Space: {url}", flush=True)
    commit = api.upload_folder(
        repo_id=REPO_ID, repo_type="space", folder_path=ROOT,
        commit_message="Deploy static climate geovisualization",
        ignore_patterns=[
            ".git/**", ".env", ".env.*", "node_modules/**",
            ".pytest_cache/**", "**/__pycache__/**", "**/*.pyc", "*.tsbuildinfo",
        ],
    )
    print(f"Commit: {commit.oid}", flush=True)
    print(f"Uploaded: https://huggingface.co/spaces/{REPO_ID}", flush=True)


if __name__ == "__main__":
    main()
