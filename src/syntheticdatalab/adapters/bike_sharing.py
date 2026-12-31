"""Import of the hourly table of UCI Bike Sharing."""

import csv
import hashlib
import io
from collections.abc import Collection
from datetime import date
from pathlib import Path
from typing import Protocol

from syntheticdatalab.domain.demand import TARGET, DemandCase, DemandTable

SCHEMA_REV = "bike-sharing-hour@1"
GROUP_KEY = "dteday"
# The numbers of these features are codes or positions in a cycle, so their size has no meaning.
CATEGORICAL = ("season", "mnth", "hr", "weekday", "weathersit")

# Lowest and highest value of each feature according to the description of the source.
_INTEGERS = {
    "season": (1, 4),
    "yr": (0, 1),
    "mnth": (1, 12),
    "hr": (0, 23),
    "holiday": (0, 1),
    "weekday": (0, 6),
    "workingday": (0, 1),
    "weathersit": (1, 4),
}
_FRACTIONS = ("temp", "atemp", "hum", "windspeed")
_FEATURES = (*_INTEGERS, *_FRACTIONS)
_COLUMNS = ["instant", GROUP_KEY, *_FEATURES, "casual", "registered", TARGET]


class DatasetManifestView(Protocol):
    """Fields of the `DatasetManifest` of ResearchKit that the import reads."""

    @property
    def sha256(self) -> object:
        """Digest of the file, read through `str`."""

    @property
    def allowed_uses(self) -> Collection[str]:
        """Permitted uses. Every other use is forbidden."""

    @property
    def group_key(self) -> str:
        """Column that assigns a case to its group."""

    @property
    def schema_rev(self) -> object:
        """Versioned schema of the table, read through `str`."""


def read_bike_sharing(path: Path, manifest: DatasetManifestView, use: str) -> DemandTable:
    """Read `hour.csv` and remove the row number and the components of the target.

    Args:
        path: Local copy of the table. Nothing is downloaded.
        manifest: Manifest that names the digest, the schema and the permitted uses.
        use: Intended use, for example `training`.

    Raises:
        ValueError: If the manifest is missing or does not match the file, if the use is
            not permitted or if the content violates the schema.
    """
    if manifest is None:
        raise ValueError("a dataset manifest is required")
    if use not in manifest.allowed_uses:
        raise ValueError(f"the use {use!r} is not permitted by the manifest")
    if str(manifest.schema_rev) != SCHEMA_REV:
        raise ValueError(f"the schema is {manifest.schema_rev}, but the import reads {SCHEMA_REV}")
    if manifest.group_key != GROUP_KEY:
        raise ValueError(f"the group key is {manifest.group_key!r} instead of {GROUP_KEY!r}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != str(manifest.sha256):
        raise ValueError("the digest of the file differs from the manifest")

    reader = csv.reader(io.StringIO(content.decode("utf-8"), newline=""))
    # An exact comparison also finds a component of the target under a new name.
    if next(reader, None) != _COLUMNS:
        raise ValueError(f"the columns differ from {SCHEMA_REV}")
    cases = []
    for row in reader:
        try:
            cases.append(_case(row))
        except ValueError as error:
            raise ValueError(f"line {reader.line_num}: {error}") from None
    return DemandTable(_FEATURES, tuple(cases))


def _case(row: list[str]) -> DemandCase:
    if len(row) != len(_COLUMNS):
        raise ValueError(f"{len(row)} fields instead of {len(_COLUMNS)}")
    fields = dict(zip(_COLUMNS, row, strict=True))
    day = fields[GROUP_KEY]
    try:
        valid = date.fromisoformat(day).isoformat() == day
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f"{GROUP_KEY} is not a date: {day!r}")
    integers = [_number(fields, name, int, *limits) for name, limits in _INTEGERS.items()]
    fractions = [_number(fields, name, float, 0, 1) for name in _FRACTIONS]
    casual, registered, total = (
        _number(fields, name, int, 0, float("inf")) for name in ("casual", "registered", TARGET)
    )
    if casual + registered != total:
        raise ValueError(f"{TARGET} is not the sum of casual and registered")
    hour = int(fields["hr"])
    return DemandCase(f"{day}-{hour:02}", day, (*integers, *fractions), total)


def _number[T: (int, float)](
    fields: dict[str, str], name: str, kind: type[T], low: float, high: float
) -> T:
    try:
        value = kind(fields[name])
    except ValueError:
        raise ValueError(f"{name} is not a number: {fields[name]!r}") from None
    if not low <= value <= high:  # Also rejects NaN.
        raise ValueError(f"{name} is out of range: {fields[name]!r}")
    return value
