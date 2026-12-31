"""Write the frozen time split of the Bike Sharing table.

The split depends on the calendar only and never on a value of the table, so the script
needs no download. An existing file with other content is never overwritten, because a
changed split needs a new protocol version.
"""

import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from syntheticdatalab.domain.lineage import split_days  # noqa: E402

TARGET = ROOT / "protocols" / "tabular" / "v1" / "splits.json"
DATASET = ROOT / "data" / "manifests" / "bike-sharing.json"
FIRST_DAY = date(2011, 1, 1)
DEVELOPMENT_START = date(2012, 7, 1)
TEST_START = date(2012, 10, 1)
LAST_DAY = date(2012, 12, 31)
EMBARGO_DAYS = 7


def content() -> str:
    """Return the split manifest as JSON text with the digest that ResearchKit expects."""
    days = [FIRST_DAY + timedelta(index) for index in range((LAST_DAY - FIRST_DAY).days + 1)]
    split = split_days(days, DEVELOPMENT_START, TEST_START, EMBARGO_DAYS)
    parts = split.partitions
    body = {
        "dataset_digest": json.loads(DATASET.read_text(encoding="utf-8"))["sha256"],
        "method": "time_block@1",
        "seed": 0,
        "partitions": {
            "development": sorted(parts.development),
            "test": sorted(parts.test),
            "train": sorted(parts.train),
        },
        "exclusions": [
            {
                "group": day,
                "reason": "Embargo before the development partition."
                if day < DEVELOPMENT_START.isoformat()
                else "Embargo before the test partition.",
            }
            for day in sorted(split.excluded)
        ],
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    return json.dumps({"id": "bike-sharing-time", **body, "digest": digest}, indent=2) + "\n"


def main() -> int:
    """Create the file, or confirm that it is unchanged."""
    text = content()
    if TARGET.exists():
        if TARGET.read_text(encoding="utf-8") == text:
            print("the frozen split is unchanged")
            return 0
        print("the frozen split differs, so a new protocol version is needed", file=sys.stderr)
        return 1
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {TARGET.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
