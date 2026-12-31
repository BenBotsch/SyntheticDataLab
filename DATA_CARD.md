# Data card

The repository contains no real dataset. `data/synthetic_examples/partition-leakage/` holds five constructed cases for the leakage tests, described by `data/manifests/partition-leakage.json`. `data/synthetic_examples/bike-sharing/` holds five constructed rows in the form of the Bike Sharing table. `examples/steel-recipe.json` describes a recipe with invented identifiers and contains no image.

| Source | Planned use | Open before use |
|---|---|---|
| UCI Bike Sharing | Real tabular reference | Terms of the weather source, declaration as forecast or retrospective estimate |
| AI4I 2020 | Integration tests only, already synthetic | Licence record, digest |
| NEU-DET | Low-data image experiments | Rights, interface of SurfaceDefectInspection, missing batch IDs |

A source stays blocked until its manifest records origin, licence, permitted use and digest.

## UCI Bike Sharing

The table contains hourly rentals of Capital Bikeshare in Washington, D.C., from 2011 and 2012 with weather and calendar values. It contains hourly counts and no records of single rides or persons. Its [manifest](data/manifests/bike-sharing.json) records the digest and the permitted uses, and [ADR-005](docs/adr/ADR-005-bike-sharing-import.md) describes known problems of the data.

Source: Fanaee-T, H. (2013). Bike Sharing. UCI Machine Learning Repository. <https://doi.org/10.24432/C5W894>. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The authors ask for a citation of Fanaee-T and Gama (2013), Event labeling combining ensemble detectors and background knowledge, <https://doi.org/10.1007/s13748-013-0040-3>.

The table is not part of the repository. These commands place it where the optional source test expects it. The folder is ignored by Git.

```sh
curl -fL --create-dirs -o data/raw/bike-sharing/archive.zip "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
python -m zipfile -e data/raw/bike-sharing/archive.zip data/raw/bike-sharing
python -m unittest discover -s tests -p test_bike_sharing.py
```
