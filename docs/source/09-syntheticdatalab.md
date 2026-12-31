## 9. SyntheticDataLab

**GitHub-Beschreibung** — Utility, fidelity and disclosure-risk benchmarks for synthetic tabular data and industrial defect augmentation.

**Erste Demo.** Eine Lernkurve zeigt, wie viel externe Vorhersagequalität bei knappem Trainingsmaterial durch klassische Augmentation, einfaches Resampling oder generative Synthese entsteht. Die Kurve zeigt auch Fälle, in denen zusätzliche Daten schaden. Später dieselbe Oberfläche für Stahloberflächen verwenden.

```mermaid
flowchart TD
    A["Quelldaten nach Gruppen trennen"] --> B["Training"]
    A --> C["Entwicklung"]
    A --> D["Versiegelter echter Test"]
    B --> E["Generator fitten"]
    E --> F["Synthetische Stichprobe"]
    F --> G["Qualität und Datenschutz prüfen"]
    B --> H["Referenztraining"]
    G --> I["Training mit Synthese"]
    C --> J["Auswahl abschließen"]
    H --> J
    I --> J
    J --> K["Beide Modelle final messen"]
    D --> K
```

### Zwei getrennte Aufgaben

**S1 · Tabellen.** [UCI Bike Sharing](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset) als reale zeitabhängige Quelle. Ziel ist beispielsweise die Prognose stündlicher Ausleihen. `cnt` ist die Summe von `casual` und `registered`. Beide Spalten als Eingabe entfernen. ID entfernen, gleiche Zeiträume zusammenhalten, Zeitreihensplits verwenden. Bei Vorhersagen nur rechtzeitig bekannte Wetterinformationen verwenden oder die Aufgabe ausdrücklich als retrospektive Schätzung deklarieren.

[AI4I 2020](https://doi.org/10.24432/C5HS5C) aus dem bestehenden Wartungsprojekt ist bereits ein synthetischer Datensatz. Er eignet sich für Integrationstests und kontrollierte Experimente zur erneuten Synthese. Das ist kein Nachweis von Train Synthetic Test Real auf realen Industrieanlagen. Bei Vorhersage von Machine Failure die einzelnen Fehlertypen nicht als Features verwenden.

**S2 · Bilder.** NEU-DET über den vorhandenen Datenadapter von SurfaceDefectInspection einbinden, soweit Rechte und Schnittstelle es zulassen. Quelldaten, Ausschnitte und abgeleitete Bilder vor der Augmentation gruppieren. Fehlende Chargen-IDs als Einschränkung angeben. Eigene Versuche mit wenigen Trainingsbildern je Klasse, weil der bestehende Test bereits nahezu gesättigt ist. Unabhängige neue Testdaten für Übertragbarkeitsaussagen einplanen.

```json
{
  "recipe_id": "steel-lowdata-v1",
  "parent_split": "steel-groups-01/train",
  "generator": {"name": "patch_composition", "revision": "1.0", "seed": 17},
  "real_train_count": 120,
  "synthetic_count": 120,
  "regime": "additive",
  "training_steps": 500,
  "sample_lineage": [
    {"id": "syn-001", "parents": ["train-17", "train-89"], "mask": "mask-001"}
  ],
  "release": "internal_evaluation_only"
}
```

### Versuchsdesign

| Studie | Fixiert | Variiert | Interpretation |
|---|---|---|---|
| TRTR | echter Test, Modell und Trainingsbudget | ausschließlich echte Trainingsmenge | Referenzkurve |
| TSTR | gleicher echter Test, gleiche Zielvariable | ausschließlich synthetische Trainingsdaten | Nutzwert der Synthese |
| Ersatz | Gesamtzahl und Optimierungsschritte | 0, 25, 50, 75, 100 % synthetisch | Ersetzbarkeit. Für Datenersparnis auch Generatorzugriff auf echte Daten begrenzen |
| Ergänzung | echte Ausgangsmenge | zusätzlich 0, 0,5×, 1×, 2× synthetisch | zusätzlicher Nutzen. Gegen Wiederholung echter Daten bei gleichem Schrittbudget testen |
| Seltene Klassen | echte Klassenverteilung im Test | Gewichtung, Oversampling, SMOTE, bedingte Synthese | tatsächlicher Nutzen für seltene Klassen |
| Wiederholte Synthese | unveränderter echter Referenztest | Zahl der Generationen und Anteil frischer Daten | Verlust seltener Muster und möglicher Model Collapse |

Für jede Stufe Generator nur auf den erlaubten Trainingsgruppen fitten. Die Stichprobe für die Downstream-Baseline muss der zugelassenen realen Ausgangsmenge entsprechen. Normalisierung, Kategorien und Imputation ebenfalls nur auf Trainingsdaten schätzen. Ausgewählte Testmetriken dürfen keine Filter für die Generierung werden.

### Verfahren

- Tabellen zuerst unabhängige Randverteilungen als schwache Kontrolle, dann Bootstrap, Gaussian Copula, CTGAN, TVAE, TabDDPM und [TabSyn](https://arxiv.org/abs/2310.09656). Kategorien, Ganzzahlen, erlaubte Werte und fachliche Abhängigkeiten über einen Constraint-Adapter prüfen. Ungültige Zeilen vor und nach Reparatur zählen.
- Bilder zuerst geometrische und photometrische Augmentation mit fachlich zulässigen Transformationen. Danach Copy-Paste mit Masken, CutPaste, VAE, GAN und latente Diffusion. [FLASH](https://arxiv.org/abs/2609.37314) motiviert die Wiederverwendung einer kontrollierten Defektbibliothek. Gegen experimentelle Artefakte wie harte Maskenränder eine Kontrollgruppe mit gleicher Verarbeitung ohne Defekt einbauen.
- Downstream jedes Mal einfaches und starkes Modell. Tabelle etwa Ridge und CatBoost, Bild HOG/SVM und ResNet18. Identische Suchbudgets und unabhängige Seeds. Bei Segmentierung Maskenherkunft und Maskenqualität zusätzlich messen.

### Vier getrennte Qualitätsachsen

| Achse | Prüfungen | Typischer Fehlschluss |
|---|---|---|
| Gültigkeit | Schema, Wertebereiche, referenzielle Integrität, Domänenregeln | Gültige Zeilen haben automatisch realistische Beziehungen |
| Verteilung | KS-Distanz, Wasserstein, Kategorienfrequenz, Korrelation, bedingte Quantile, FID/KID für Bilder | Gute marginale Verteilungen erhalten alle Zusammenhänge |
| Nutzen | reale Test-MAE, Macro-F1, PR-AUC, Recall pro Klasse, Lernkurve und SQL-Abfragen | Ähnliche Daten steigern automatisch den Modellnutzen |
| Offenlegungsrisiko | exakte Kopien, nächste Nachbarn gegen unabhängige Kontrollgruppe, Singling-out, Linkability und Inference mit autorisierten Daten | Generierte Daten sind automatisch anonym |

[SDMetrics Diagnostics](https://docs.sdv.dev/sdmetrics/data-metrics/diagnostic) hilft bei formaler Qualität. [TabQueryBench](https://arxiv.org/abs/2607.03926) ergänzt analytische Abfragen. [Anonymeter](https://github.com/statice/anonymeter) kann empirische Risiken auf geeigneten Tabellen untersuchen. Für ein formales Differential-Privacy-Versprechen müssen Nachbarschaftsdefinition, Clipping, Mechanismus, Privacy Accountant und gesamtes Budget über alle Trainingsläufe nachvollziehbar sein. Ein guter Ähnlichkeitstest leistet das nicht.

Beispiel einer vorab fixierten Abfrage auf Entwicklungsdaten und einer gleich aufgebauten synthetischen Tabelle, jeweils separat ausführen.

```sql
SELECT season, workingday, hr, COUNT(*) AS n, AVG(cnt) AS mean_count
FROM demand
GROUP BY season, workingday, hr
ORDER BY season, workingday, hr;
```

Fehlende Gruppen separat zählen. Für gemeinsame Gruppen gewichtete absolute Differenz der Mittelwerte und größten Fehler berichten. Gewichte aus der Referenzverteilung nehmen. Bei unterschiedlich großen Stichproben Anteilswerte statt roher Zeilenzahlen vergleichen. Eine finale Query-Suite gegen den Holdout erst nach dem Einfrieren ausführen.

**Freigabe.** Die Erzeugung eines Datensatzes und seine Veröffentlichung sind zwei Entscheidungen. Nur erlaubte, dokumentierte und geprüfte Artefakte exportieren. Bei ungeklärten Rechten lediglich Rezept, künstliche Mini-Fixtures und aggregierte Ergebnisse veröffentlichen. Jede Datei erhält Herkunft, Generatorrevision und Verwendungsgrenzen. Ein neues synthetisches Datenprodukt darf in einem anderen Labor nur über dessen expliziten Datenimport in dessen Trainingspartition gelangen.

