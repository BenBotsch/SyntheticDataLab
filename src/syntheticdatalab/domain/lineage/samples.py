"""Origin of synthetic samples and its check against the training partition."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from syntheticdatalab.domain.lineage.partitions import LeakageError, Partitions


@dataclass(frozen=True, slots=True)
class Lineage:
    """Origin of one synthetic sample.

    A direct transformation names its real parents. A purely generative method has no
    parents and names the manifest of the data on which its generator was fitted.

    Attributes:
        sample_id: Identifier of the synthetic sample.
        parent_ids: Identifiers of the real cases, not of their groups.
        training_manifest: Digest of the fit dataset. Required for a generative method.
        recipe_digest: Digest of the recipe.
        transformation: Name of the direct transformation, or None for a purely
            generative method. There is no default, so the choice is always explicit.
    """

    sample_id: str
    parent_ids: tuple[str, ...]
    training_manifest: str | None
    recipe_digest: str
    transformation: str | None

    def __post_init__(self) -> None:
        """Reject a record that does not state its origin."""
        if not self.sample_id or not self.recipe_digest:
            raise ValueError("sample_id and recipe_digest are required")
        # A plain text would pass as a sequence of one-letter parents.
        if not isinstance(self.parent_ids, tuple):
            raise ValueError(f"sample {self.sample_id!r}: parent_ids is not a tuple")
        if self.transformation == "":
            raise ValueError(f"sample {self.sample_id!r}: the transformation has no name")
        if self.transformation is not None and not self.parent_ids:
            raise ValueError(f"sample {self.sample_id!r}: a direct transformation needs a parent")
        if self.transformation is None and self.parent_ids:
            raise ValueError(f"sample {self.sample_id!r}: a generative method names parents")
        if self.transformation is None and not self.training_manifest:
            raise ValueError(f"sample {self.sample_id!r}: training_manifest is missing")


@dataclass(frozen=True, slots=True)
class ObservedFit:
    """Groups that a generator actually read during its fit.

    Attributes:
        training_manifest: Digest of the fit dataset.
        observed: Groups in the data that the generator read.
        permitted: Groups that the current stage allows, for example a low-data subset.
    """

    training_manifest: str
    observed: frozenset[str]
    permitted: frozenset[str]

    def __post_init__(self) -> None:
        """Reject a fit without a manifest or without data."""
        if not self.training_manifest:
            raise ValueError("training_manifest is missing")
        if not self.observed:
            raise ValueError(f"fit {self.training_manifest!r} observed no groups")


def check_lineage(
    samples: Iterable[Lineage],
    partitions: Partitions,
    group_of: Mapping[str, str],
    fits: Iterable[ObservedFit] = (),
) -> None:
    """Stop when a synthetic sample or a fit goes back to data outside of training.

    Args:
        samples: Origin of all synthetic samples of the run.
        partitions: Checked partitions of the real data.
        group_of: Group of each real case.
        fits: All fits of the run. They are checked even if no sample refers to them.

    Raises:
        LeakageError: If a parent or a fitted group is not in the training partition,
            if a fit read a group that was not permitted, or if an origin is unknown.
    """
    manifests: set[str] = set()
    for fit in fits:
        name = f"fit {fit.training_manifest!r}"
        if fit.training_manifest in manifests:
            raise LeakageError(f"two fits share the manifest {fit.training_manifest!r}")
        manifests.add(fit.training_manifest)
        _require_subset(fit.permitted, partitions.train, f"{name}: outside the training partition")
        _require_subset(fit.observed, fit.permitted, f"{name}: not permitted")

    for sample in samples:
        name = f"sample {sample.sample_id!r}"
        # A direct transformation may use a fitted component, so its manifest counts too.
        if sample.training_manifest is not None and sample.training_manifest not in manifests:
            raise LeakageError(f"{name}: no recorded fit for its training manifest")
        unknown = [parent for parent in sample.parent_ids if parent not in group_of]
        if unknown:
            raise LeakageError(f"{name}: parent {unknown[0]!r} has an unknown group")
        groups = {group_of[parent] for parent in sample.parent_ids}
        _require_subset(groups, partitions.train, f"{name}: outside the training partition")


def _require_subset(
    groups: set[str] | frozenset[str], allowed: frozenset[str], problem: str
) -> None:
    extra = sorted(groups - allowed)
    if extra:
        raise LeakageError(f"{problem}, {len(extra)} groups, for example {extra[0]!r}")
