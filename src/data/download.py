"""Download the Home Credit Default Risk dataset from Kaggle into data/raw/home-credit.

Before the first run (each team member does this themselves):
1. Log in to Kaggle and accept the competition rules:
   https://www.kaggle.com/competitions/home-credit-default-risk/rules
2. Log in to the Kaggle client once, from the activated virtual environment:
       kaggle auth login
   (Alternative: generate a token at https://www.kaggle.com/settings/api and save it
   as %USERPROFILE%\\.kaggle\\access_token.) Never commit or share the token.

Usage (from the repo root, with the virtual environment active):
    python -m src.data.download          # download (if needed) and extract
    python -m src.data.download --check  # only report which files are present

Manual fallback: download the zip from the competition's "Data" tab, put it in
data/raw/home-credit/, and run `python -m src.data.download` to extract it.
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

from src.config import HOME_CREDIT_DIR, ROOT

COMPETITION = "home-credit-default-risk"
RULES_URL = f"https://www.kaggle.com/competitions/{COMPETITION}/rules"

EXPECTED_FILES = [
    "application_train.csv",
    "application_test.csv",
    "bureau.csv",
    "bureau_balance.csv",
    "previous_application.csv",
    "POS_CASH_balance.csv",
    "installments_payments.csv",
    "credit_card_balance.csv",
    "HomeCredit_columns_description.csv",
]

AUTH_HELP = (
    "Kaggle login required. Run `kaggle auth login` from the activated virtual "
    "environment, or see https://www.kaggle.com/settings/api."
)


def missing_files(directory: Path = HOME_CREDIT_DIR) -> list[str]:
    return [name for name in EXPECTED_FILES if not (directory / name).exists()]


def download(directory: Path) -> None:
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        sys.exit("The 'kaggle' package is missing. Run: pip install -r requirements.txt")
    except Exception as exc:  # some kaggle versions try to authenticate on import
        sys.exit(f"{AUTH_HELP}\n({exc})")

    api = KaggleApi()
    try:
        api.authenticate()
    except Exception as exc:
        sys.exit(f"{AUTH_HELP}\n({exc})")

    print(f"Downloading '{COMPETITION}' (about 700 MB) ...", flush=True)
    try:
        api.competition_download_files(COMPETITION, path=str(directory), quiet=False)
    except Exception as exc:
        sys.exit(
            f"Download failed: {exc}\n"
            f"If this is a 403 Forbidden error, accept the competition rules first: {RULES_URL}"
        )


def extract_zips(directory: Path) -> None:
    """Extract every zip in `directory`, including zips that were inside other zips."""
    done: set[Path] = set()
    while pending := [p for p in sorted(directory.glob("*.zip")) if p not in done]:
        for zip_path in pending:
            print(f"Extracting {zip_path.name} ...")
            try:
                with zipfile.ZipFile(zip_path) as zf:
                    zf.extractall(directory)
            except zipfile.BadZipFile:
                sys.exit(f"{zip_path.name} is incomplete or corrupt. Delete it and run again.")
            done.add(zip_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Download the Home Credit dataset.")
    parser.add_argument("--check", action="store_true", help="only report which files are present")
    args = parser.parse_args()

    HOME_CREDIT_DIR.mkdir(parents=True, exist_ok=True)
    shown_dir = HOME_CREDIT_DIR.relative_to(ROOT)

    if not args.check and missing_files():
        if not any(HOME_CREDIT_DIR.glob("*.zip")):
            download(HOME_CREDIT_DIR)
        extract_zips(HOME_CREDIT_DIR)

    missing = missing_files()
    if missing:
        print(f"Missing in {shown_dir}: {', '.join(missing)}")
        sys.exit(1)
    print(f"All {len(EXPECTED_FILES)} Home Credit files are in {shown_dir}.")


if __name__ == "__main__":
    main()
