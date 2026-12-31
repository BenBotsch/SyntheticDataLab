# Data card

The repository contains no real dataset. `data/synthetic_examples/partition-leakage/` holds five constructed cases for the leakage tests, described by `data/manifests/partition-leakage.json`. `examples/steel-recipe.json` describes a recipe with invented identifiers and contains no image.

| Source | Planned use | Open before use |
|---|---|---|
| UCI Bike Sharing | Real tabular reference | Licence record, digest, handling of target components |
| AI4I 2020 | Integration tests only, already synthetic | Licence record, digest |
| NEU-DET | Low-data image experiments | Rights, interface of SurfaceDefectInspection, missing batch IDs |

A source stays blocked until its manifest records origin, licence, permitted use and digest.
