# SyntheticDataLab · Forschungs- und Implementierungsleitfaden

**Verbessern generierte Trainingsbeispiele die Vorhersage auf unangetasteten realen Daten gegenüber gleich teurem Resampling?**

GitHub-Portfolio von Ben Botsch · Stand 31. Dezember 2026 · Technischer Entwurf für ein eigenständiges Repository

Die Python-Beispiele in Lesereihenfolge in eine gemeinsame Datei `demo.py` übernehmen und mit `python demo.py` unter Python 3.12 ausführen. Die Assertions prüfen kleine konstruierte Fälle. Die vollständige Anwendung und die wissenschaftlichen Vergleiche sind geplant. Messwerte in Rechenbeispielen sind keine Projektergebnisse. Quellen und Paper sind bei den jeweiligen Methoden verlinkt.

1. [Ziel und Fachverfahren](#1-ziel-und-fachverfahren)
2. [Vertiefung und Referenztests](#2-vertiefung-und-referenztests)
3. [Architektur und Module](#3-architektur-und-module)
4. [Datenverträge und API](#4-datenverträge-und-api)
5. [Benchmark und Aktualisierung](#5-benchmark-und-aktualisierung)
6. [Betrieb und Sicherheit](#6-betrieb-und-sicherheit)
7. [Umsetzungsplan und Abnahme](#7-umsetzungsplan-und-abnahme)

## 1. Ziel und Fachverfahren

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

## 2. Vertiefung und Referenztests

### Experiment S3 – Qualität bei knappen Daten

[TabDiff](https://arxiv.org/abs/2410.20626) liefert einen Kandidaten für gemischte kategoriale und numerische Felder. [Synthcity](https://arxiv.org/abs/2301.07573) ist eine Referenz für modulare Generatorvergleiche. [CutPaste](https://arxiv.org/abs/2104.04015) nutzt künstliche Veränderungen für selbstüberwachtes Lernen. Diese Lernaufgabe getrennt von einer überwachten Defektklassifikation berichten. Aussagen zu verschiedenen Zielgrößen sind nicht direkt vergleichbar.

```mermaid
flowchart TD
    A["Reale Trainingsgruppen"] --> B["Zugelassene Teilmenge je Budget"]
    B --> C["Unveränderte Daten wiederholen"]
    B --> D["Generator trainieren"]
    D --> E["Stichprobe validieren"]
    E --> F["Nur synthetisch"]
    E --> G["Gemischt mit Originalen"]
    C --> H["Gleiche Downstream-Aufgabe"]
    F --> H
    G --> H
    H --> I["Vergleich auf realen Gruppen"]
```

| Objekt | Felder | Invariante |
|---|---|---|
| Budget | real_rows_seen, unique_groups, optimizer_steps, fit_seconds | auch Datenzugriff des Generators zählen |
| Recipe | generator, revision, seed, constraints, conditioning | keine Teststatistik als Zielverteilung |
| Lineage | sample_id, parent_ids, training_manifest, recipe_digest, transformation | bei rein generativen Verfahren statt erfundener Eltern auf Trainingsmanifest verweisen |
| Violation | rule_id, severity, sample_ref, stage, disposition | Rohfehler und Reparaturen separat zählen |
| UtilityTrial | downstream_hash, split, generator_seed, learner_seed, metric | mehrere Lernseeds pro Generator möglich |
| ReleaseReview | data_rights, privacy_review, utility_summary, approved_artifacts | keine Freigabe über einen gemittelten Gesamtscore |

### Modellnutzen und Verteilungsfehler

Bei erwarteten Fehlern $L$ auf derselben realen Testmenge beschreibt der relative Gewinn

$$
G=\frac{L_{real}-L_{mix}}{L_{real}}.
$$

Mit MAE 40 für Resampling und 36 für das Mischmodell beträgt $G=0{,}10$. Ist der Referenzfehler null, nur die absolute Differenz melden. Für Scores mit Richtung maximieren die Vorzeichen entsprechend festlegen. Diese Zahlen sind Rechenbeispiele.

Für Kategorien mit Häufigkeitsverteilungen $P,Q$ ist die Total-Variation-Distanz

$$
TV(P,Q)=\tfrac12\sum_{c\in C}|P(c)-Q(c)|.
$$

$C$ ist die Vereinigung aller Kategorien einschließlich einer eigenen fehlenden Kategorie. Bei $P=(0{,}75,0{,}25)$ und $Q=(0{,}5,0{,}5)$ beträgt die Distanz 0,25. Für kontinuierliche Größen zusätzlich Quantilabweichungen, Wasserstein- oder KS-Distanzen erfassen. Korrelationen und konditionale Fehler nach Zeit und seltenen Klassen separat berichten.

### Ausführbare Kontrolle für Partitionen und Kategorien

```python
from collections import Counter
from itertools import combinations

def check_split(parts, parent_groups):
    if set(parts) != {"train", "dev", "test"} or not all(parts.values()):
        raise ValueError("missing partition")
    for a, b in combinations(parts, 2):
        if set(parts[a]) & set(parts[b]):
            raise ValueError("group leakage")
    for parents in parent_groups:
        if not parents or not set(parents) <= set(parts["train"]):
            raise ValueError("invalid parents")

def tv(a, b):
    x, y = Counter(a), Counter(b)
    if not x or not y:
        raise ValueError("empty")
    return sum(abs(x[v] / x.total() - y[v] / y.total())
               for v in x.keys() | y.keys()) / 2

parts = {"train": {"u", "v"}, "dev": {"w"}, "test": {"z"}}
check_split(parts, [{"u", "v"}])
assert tv("aaab", "aabb") == 0.25
try:
    check_split(parts, [{"u", "z"}])
except ValueError as exc:
    assert str(exc) == "invalid parents"
else:
    raise AssertionError("test parent accepted")
```

Die Elternprüfung gilt für direkte Transformationen. Für Diffusionsmodelle stattdessen den tatsächlich beobachteten Fit-Datensatz protokollieren und dessen Gruppen gegen die Zulassungsliste prüfen. Bei gruppierten Zeitreihen zusätzlich Reihenfolge, Datenverfügbarkeit und Sperrfenster validieren.

**Rechenbudget.** Ein Pilot mit drei realen Mengen, vier Rezepten, drei Generatorseeds, zwei Lernseeds und zwei Downstream-Modellen erfordert bis zu 144 Modelltrainings. Identische deterministische Baselines nur einmal pro tatsächlich variierender Kombination rechnen. Erst einen CPU-Durchlauf auf kleiner Menge durchführen und die geplante Laufzeit aus dem Messwert extrapolieren. Ein Vergleich bei identischer Schrittzahl misst einen anderen Effekt als ein Vergleich bei identischer Gesamtzeit einschließlich Generatortraining.

**Auswertung von Ergebnissen.** Steigt der Nutzen nur gegenüber einer zu kurz trainierten Baseline, ist ein Synthesevorteil nicht belegt. Steigt er nur für einen einzelnen Klassifikator, den Nutzen modellspezifisch formulieren. Bei verbesserten Durchschnittswerten und verschlechterter seltener Klasse keine pauschale Empfehlung abgeben. Ist eine Weitergabe der Originaldaten ungeklärt, auch bei guter Modellqualität den Datensatzexport sperren.

## 3. Architektur und Module

### Grenzen des Repositories

SurfaceDefectInspection liefert Bildmodelle, PredictiveMaintenanceMLOps eine Integrationsstrecke. Exportierte Datenprodukte werden über ein signiertes Manifest konsumiert. Die Anwendung startet als modularer Monolith. Die Domäne bleibt unabhängig von UI, Datenbanken, Modellanbietern und Netzwerk. ResearchKit ist das im Portfolio vorgeschlagene gemeinsame Repository. Die Namen der Pakete und Schnittstellen sind Planungsentscheidungen.

```mermaid
flowchart TD
    UI["React oder CLI"] --> UC["Anwendungsfälle"]
    UC --> DOM["SyntheticDataLab Fachlogik"]
    UC --> PORT["Fachliche Ports"]
    IMP["Adapter und Strategien"] --> PORT
    BOOT["Composition Root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit Verträge"]
    RUN["Benchmark Runner"] --> UC
    RUN --> SC["Separater Scorer mit Referenzen"]
```

Die Pfeile zeigen Abhängigkeiten. Konkrete Adapter implementieren die Ports. Der Runner übergibt dem Scorer erst nach dem Abschluss unveränderliche Vorhersagen. Der Modellprozess erhält keinen Zugriff auf die versteckten Referenzen.

```text
SyntheticDataLab/
  apps/{cli/,api/,web/}
  src/syntheticdatalab/
    domain/{recipe/,lineage/,generator/,utility/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{duckdb/,sdmetrics/,tabdiff/,steel_images/}
    bootstrap/
  protocols/synthetic.demand/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml · uv.lock · README.md · AGENTS.md
  MODEL_CARD.md · DATA_CARD.md · CITATION.cff · SECURITY.md · LICENSE
```

| Fachmodul | Schnittstelle | Erster Vertragstest |
|---|---|---|
| `recipe` | `RecipeValidator.check` | Trainingsbudget vor dem Fit prüfen |
| `lineage` | `Lineage.validate` | Testgruppe als Elternteil sperren |
| `generator` | `Synthesizer.sample` | Identische Seed-Konfiguration dokumentieren |
| `utility` | `Evaluator.score` | Reales Testset bleibt unverändert |

**UI.** Regler für reale Ausgangsmenge und synthetischen Zusatz getrennt halten. Für jeden Punkt Verteilungsfehler, Modellnutzen und Freigabegrund aufklappen.

**ResearchKit.** Zuerst `bb-research-contracts`, `bb-research-bench` und `bb-research-testkit` als schmale Pakete. Optionale Bausteine für dieses Projekt sind artifacts, uncertainty, integrations. Eigene Lockdatei im Fachrepo, veröffentlichte Wheels statt relativer Pfade. Gemeinsame Schnittstellen als Protocols mit typisierten Eingaben und Ergebnissen. Eine neue Strategie bekommt einen freigegebenen [Entry Point](https://packaging.python.org/en/latest/specifications/entry-points/), eine unveränderliche ID, eine Version und einen Vertragstest. Keine Imports aus beliebigem Nutzertext. Änderungen vor Freigabe mit einem Mini-Lauf in jedem betroffenen Consumer testen. Der gemeinsame [uv-Workspace](https://docs.astral.sh/uv/concepts/workspaces/) bleibt auf die zentralen Pakete beschränkt.

### Design Patterns als konkrete Entscheidungen

| Problem | Muster | Umsetzung und Abnahmetest |
|---|---|---|
| Modell oder Datenbank wechseln | Ports & Adapters, Dependency Inversion | Domäne importiert keine Anbieter-SDKs. Derselbe Test läuft mit Fake und echtem Adapter |
| Algorithmen vergleichen | Strategy | Konfiguration wählt registrierte Strategie, gleiche Eingaben für alle |
| Objekte zusammensetzen | Composition Root und Factory | Nur `bootstrap/` erzeugt konkrete Clients. Keine global editierbare Registry |
| Teure Schritte wiederholen | Pipeline mit unveränderlichen Zwischenprodukten | Nach Parserwechsel werden nur abhängige Indizes und Ausgaben neu berechnet |
| Fachliche Fallzustände | State Machine | Ungültiger Übergang von Entwurf zu Veröffentlichung schlägt fehl |
| Lange Jobs | Command und idempotente Verarbeitung | Doppelte Jobzustellung erzeugt genau eine gültige Publikation |
| Seiteneffekte bei DB-Schreibvorgängen | Transactional Outbox bei asynchronem Betrieb | Status und Ereignis in gleicher Transaktion, Consumer dedupliziert |
| Externe Formate ändern sich | Anti-Corruption Layer | FHIR, DICOM, Gesetzes-XML und Simulatorformate an der Grenze übersetzen |
| Metriken und Limits | Decorator | Zeit und Speicher messen, ohne Modellcode zu ändern |
| Neue Algorithmen erproben | Shadow Mode und Feature Flag | Kandidat schreibt eigenen Ergebnissatz, keine Auswirkung auf Referenzentscheidungen |

Für lokale Experimente reicht ein Prozess mit CLI. Erst GPU-Auslastung, fehleranfällige Decoder oder besondere Datenrechte rechtfertigen getrennte Worker. Bei nicht vertrauenswürdigen Medien ist Prozessisolation von Beginn an einzuplanen.

## 4. Datenverträge und API

### Gemeinsames Datenmodell

```mermaid
erDiagram
    DATASET ||--o{ SPLIT : defines
    SPLIT ||--o{ RUN : supplies
    PROTOCOL ||--o{ RUN : governs
    COMPONENT ||--o{ RUN : implements
    RUN ||--o{ PREDICTION : produces
    RUN ||--o{ ARTIFACT : writes
    PREDICTION ||--o{ EVIDENCE : cites
    RUN ||--o{ SCORE : measures
    SCORE }o--|| METRIC : uses
    RUN ||--o{ REVIEW : receives
```

Das Diagramm zeigt die primäre Komponente eines Runs. Weitere Modelle, Promptversionen, Indizes und Simulatoren werden in einer Zuordnung `run_components(run_id, role, component_id, digest)` gespeichert. Eine Prediction kann mehrere Belege referenzieren. Den Katalog gemeinsam genutzter Belege über eine Zuordnungstabelle anbinden.

| Objekt | Pflichtfelder und Typen | Invarianten |
|---|---|---|
| DatasetManifest | id, revision, sha256, source_uri, license_ref, allowed_uses[], sensitivity, group_key, schema_rev | Herkunft und erlaubte Nutzung müssen geklärt sein |
| SplitManifest | id, dataset_digest, method, seed, partitions, exclusions, digest | Keine Gruppe in verschiedenen Partitionen |
| ComponentSpec | id, version, kind, entrypoint, digest, params, capabilities[], license_ref | Aufgelöste Konfiguration archivieren |
| Protocol | id, version, task, input_schema, label_schema, metric_specs[], budget, stop_rules | Keine nachträgliche Änderung beim Ergebnisvergleich |
| RunSpec | id, study_id, protocol_ref, components[], seed, split_ref, environment_ref, config_digest | ID für Ausführung, Fingerprint für Inhalt |
| Prediction | run_id, case_id, status, value, confidence, evidence_ids[], reason_code | Abstention hat leeren Wert und Grund, Erfolg hat wohldefinierten Wert |
| Evidence | id, source_snapshot, locator, extracted_at, valid_from, valid_to, relation | Locator verweist auf konkrete Passage, Region oder Zeitspanne |
| MetricSpec | name, version, unit, direction, population, aggregation, missing_policy | Grenzfälle und Nenner dokumentieren |
| Score | run_id, metric_ref, stratum, estimate, n, lower, upper, method | Fehlender Wert mit Grund, keine stillen Nullen |
| Artifact | id, uri, media_type, size_bytes, digest, access_class, retention | Vertraulichkeit des Ausgangsmaterials vererben |
| Review | artifact_digest, reviewer_role, decision, rationale, reviewed_at | Änderung am Dokument hebt Freigabe auf |

UTC-Zeitstempel in RFC 3339, lokale Rechtsdaten als Kalendertag mit Zuständigkeitsbereich, physikalische Größen immer mit Einheit. Konfidenz nur als Wahrscheinlichkeit kennzeichnen, wenn Ereignis, Referenzpopulation und Kalibrierung definiert sind. Geld in Minor Units oder Decimal, kein gerundeter Displaywert als Recheneingabe. Rohdaten, abgeleitete Tabellen und veröffentlichbare Zusammenfassungen getrennt speichern.

### Studienplan für dieses Repository

```json
{
  "schema_version": "1.0",
  "study_id": "sy-pilot-001",
  "protocol": "synthetic.demand@1",
  "dataset": "syntheticdatalab-fixtures@1",
  "split": "time_block@1",
  "group_key": "time_block",
  "variants": [
    {
      "id": "real_resample",
      "revision": "1"
    },
    {
      "id": "copula_mix",
      "revision": "1"
    }
  ],
  "primary": "real_test_mae@1",
  "direction": "min",
  "seeds": [
    17,
    29,
    43
  ],
  "network": "disabled",
  "fixed": {
    "target": "cnt",
    "optimizer_steps": 500,
    "excluded_features": [
      "instant",
      "casual",
      "registered"
    ]
  }
}
```

Das Beispiel ist eine Konfigurationsvorlage. Vor Ausführung alle symbolischen IDs auf reale Versionen, Rechte und Hashes auflösen. Fixtures prüfen die Mechanik. Für aussagekräftige Messungen eigene Entwicklungs- und Testmanifeste einfrieren.

### Maschinenlesbares Minimalformat für Metriken

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["run_id", "metric", "n", "estimate", "status"],
  "properties": {
    "run_id": {"type": "string", "minLength": 1},
    "metric": {"type": "string", "pattern": "^[a-z_]+@[1-9][0-9]*$"},
    "n": {"type": "integer", "minimum": 0},
    "estimate": {"type": ["number", "null"]},
    "status": {"enum": ["ok", "undefined", "failed"]}
  },
  "if": {"properties": {"status": {"const": "ok"}}},
  "then": {"properties": {"estimate": {"type": "number"}, "n": {"minimum": 1}}},
  "else": {"properties": {"estimate": {"type": "null"}}}
}
```

Die vollständige Schemafamilie braucht zusätzlich Wertebereiche je Metrik, Strata, Intervallmethode und Fehlergründe. Zwischen `undefined` etwa bei fehlenden Positivfällen und einem technischen Fehler unterscheiden. Ein Importer validiert erst das Schema, dann Fremdschlüssel und domänenübergreifende Invarianten.

### Schnitte für API, CLI und MCP

| Operation | Schnittstelle | Semantik |
|---|---|---|
| Studie prüfen | `POST /v1/studies/validate` | Verweist auf bekannte Ressourcen, keine Trainingsausführung |
| Run starten | `POST /v1/runs` | Idempotency-Key pro Benutzer und Inhalt, 202 und Run-ID |
| Fortschritt | `GET /v1/runs/{id}/events` | SSE mit monotoner Sequenznummer und Resume |
| Unterbrechen | `POST /v1/runs/{id}/cancel` | Kooperativer Abbruch, keine Veröffentlichung halber Artefakte |
| Vergleichen | `POST /v1/comparisons` | Bei unpassenden Protokollen 409 mit Differenzliste |
| Freigeben | `POST /v1/reviews` | Digest, Rollenprüfung, Begründung und erwartete Revision |
| Bericht | `GET /v1/reports/{id}` | Nur autorisierte redigierte Ansicht, keine freien Dateipfade |

Die CLI ruft lokal dieselben Use Cases auf. Vorschlag für spätere Befehle ist `research validate study.json`, `research run study.json --offline` und `research compare A B`. MCP zunächst auf `list_protocols`, `get_run_summary` und `compare_runs` beschränken. Keine beliebigen Shell-Befehle, Datenbankabfragen oder Übergabe freier Server-URLs.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated
    Validated --> Queued
    Queued --> Running
    Running --> Scored
    Running --> Failed
    Running --> Cancelled
    Scored --> Reviewed
    Reviewed --> Published
    Reviewed --> Rejected
    Failed --> [*]
    Cancelled --> [*]
    Published --> [*]
    Rejected --> [*]
```

Ein Retry ist ein neuer Versuch mit `parent_run_id`. Pro Versuch gelten eigene Artefaktpfade. Beim Wiederaufnehmen müssen Eingaben, Checkpointversion und Zustände der Zufallsgeneratoren passen. Für teure Jobs einen Lease mit Ablaufzeit und Heartbeat nutzen.

### Datenbankkern für ein lokales Experiment

```sql
CREATE TABLE runs (
  run_id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  protocol_digest TEXT NOT NULL,
  split_digest TEXT NOT NULL,
  component_digest TEXT NOT NULL,
  seed INTEGER NOT NULL,
  attempt INTEGER NOT NULL CHECK (attempt > 0),
  state TEXT NOT NULL,
  UNIQUE(study_id, protocol_digest, split_digest, component_digest, seed, attempt)
);
CREATE TABLE predictions (
  run_id TEXT NOT NULL REFERENCES runs(run_id),
  case_id TEXT NOT NULL,
  group_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('ok','abstain','failed')),
  value_json TEXT,
  reason_code TEXT,
  PRIMARY KEY(run_id, case_id),
  CHECK ((status = 'ok' AND value_json IS NOT NULL)
      OR (status <> 'ok' AND value_json IS NULL AND reason_code IS NOT NULL))
);
```

Für diesen Ausschnitt umfasst `component_digest` die aufgelöste Strategie einschließlich Konfiguration und Umgebung. Bei SQLite Fremdschlüssel pro Verbindung aktivieren. Vor Freigabe mit dem Splitmanifest abgleichen, ob alle erwarteten Fälle genau einmal vorliegen. Das SQL erzwingt keine gültige JSON-Struktur. Diese Prüfung übernimmt die Vertragsschicht.

## 5. Benchmark und Aktualisierung

### Was ein fairer Vergleich verlangt

Vor dem ersten Ergebnis die Hypothese, den Anwendungsbereich, Ausschlüsse, Mindestverbesserung, Primärmetrik und maximal akzeptablen Schaden festlegen. Protokolländerungen im Git-Verlauf begründen. Es gibt keinen fachübergreifenden Gesamtscore, der juristische Fehler gegen niedrigere GPU-Kosten verrechnet.

```mermaid
flowchart TD
    H["Hypothese und Budget einfrieren"] --> D["Datenrechte und Gruppen prüfen"]
    D --> V["Train und Entwicklung"]
    V --> K["Kandidat und Schwelle fixieren"]
    K --> T["Versiegelter Test mit Baseline"]
    T --> P["Paarweiser Vergleich und Fehleranalyse"]
    P --> G{"Kriterien erfüllt?"}
    G -->|Ja| R["Review und versionierter Bericht"]
    G -->|Nein| N["Negatives Ergebnis dokumentieren"]
    N --> H
```

| Suite | Zweck | Daten | Ausführung |
|---|---|---|---|
| smoke | Installation und Vertragsprüfung | kleine künstliche Grenzfälle | jeder PR, CPU, offline |
| regression | bekannte Fehler reproduzieren | öffentliche versionierte Fixtures | PR mit betroffenen Komponenten |
| development | Modellwahl und Ablationen | train/dev, beliebig oft, Tests protokolliert | manuell oder geplant |
| release | finale Aussage | zuvor unberührter Holdout | kontrollierter Releasejob |
| external | Übertragbarkeit | andere Quelle, Zeit, Einrichtung, Generator oder Klima | vor weitergehenden Aussagen |

Ein öffentlicher Test mit veröffentlichten Labels ist eine Regressionssuite. Für neue wissenschaftliche Aussagen jeweils frische oder extern verwaltete Testfälle vorsehen. Nach Sichtung fehlerhafter Testfälle betroffene Fälle ins Entwicklungsset der nächsten Generation überführen und die historische Auswertung erhalten.

### Einheit des Vergleichs

| Labor | Trenneinheit beim Split | Auswertung | Belastungstest |
|---|---|---|---|
| SyntheticDataLab | reale Quellgruppe vor jeder Transformation | reale Testgruppen und Generatorseeds | seltene Klasse, neue Maschine |

Fälle mit mehreren Gruppenbezügen über verbundene Komponenten zusammenführen. Wenn eine Komponente fast den gesamten Datensatz umfasst, Aufgabe oder Datengrundlage ändern und die Einschränkung dokumentieren. Eine höhere Zahl an Einzelbildern ersetzt keine unabhängigen Ursprünge.

### Statistische Auswertung

Für gepaarte Scores $s$ pro unabhängiger Einheit $i$:

$$
\Delta=\frac{1}{n}\sum_{i=1}^{n}(s_{B,i}-s_{A,i}).
$$

Bei Kostenmetriken die gewünschte Richtung im Bericht ausdrücklich markieren. Beim Bootstrap dieselben gezogenen Gruppen für A und B verwenden. Nichtadditive Metriken wie PR-AUC auf den gezogenen Rohvorhersagen jeweils vollständig neu berechnen. Für zeitliche Abhängigkeiten Block-Bootstrap, für gepaarte binäre Ergebnisse bei unabhängigen Paaren McNemar, für viele bestätigende Vergleiche beispielsweise Holm-Korrektur verwenden. Konfidenzintervalle, Effektgröße und Fallanzahl ausweisen. Bei wenigen Gruppen Einzelergebnisse und Unsicherheit offenlegen.

- **Fehlerquoten.** Geplante Fälle bleiben im Nenner. Technische Abbrüche, fachliche Enthaltung und falsche Antworten getrennt ausweisen. Bedingte Qualität immer neben Coverage berichten.
- **Kalibrierung.** Brier Score als Mittel von $(p_i-y_i)^2$, Reliability Diagram und ECE mit vorab definierten Bin-Grenzen. Kalibrator auf separater Validierungsmenge fitten. Temperature Scaling, Platt Scaling und Isotonic Regression gegeneinander prüfen.
- **Unsicherheit.** Ensembles, MC Dropout und konforme Vorhersagemengen als optionale Strategien. Garantien konformer Verfahren hängen u. a. von der Austauschbarkeit der Daten ab. Bei Verteilungswechsel Abdeckung erneut messen.
- **Leistung.** Kaltstart separat, Warm-up fest, gleiche Parallelität und Batchgröße, GPU vor Zeitmessung synchronisieren. p50/p95, Durchsatz, Peak RAM/VRAM, Token, Modellgröße und Kosten pro erfolgreichem Fall berichten.
- **Stochastik.** Pilot mit mehreren Seeds, danach Stichprobenumfang nach beobachteter Streuung und kleinster relevanter Differenz planen. Bei RL zusätzlich Interquartilsmittel und Leistungsprofile nach [Agarwal et al.](https://arxiv.org/abs/2108.13264) prüfen.

### Ein neues Verfahren hinzufügen

1. Paper, Lizenz, behauptete Verbesserung, erwartete Fehler und Rechenbudget in `research/papers/` erfassen.
2. Eigenen Adapter mit stabiler ID schreiben. Trainingszugriff über separaten Fit-Port, Inferenz ohne Zugriff auf Labels.
3. Testfälle für leere Eingabe, falsche Version, Timeout, beschädigtes Artefakt und reproduzierbare Ausgabe ergänzen.
4. Identische Daten und Einstellungen auf der Entwicklungssuite wiedergeben. Erst nur eine Komponente wechseln.
5. Zwei Modi unterscheiden. Gleiche Ressourcen beantworten die Effizienzfrage. Gleiches Tuningbudget je Modell beantwortet die Frage nach bestmöglicher Leistung.
6. Schwellenwerte vor dem finalen Test sperren. Baseline und Kandidat im selben Laufkontext ausführen.
7. Ergebnis, Negativbefunde, Kosten, bekannte Grenzen und Migration dokumentieren. Erst nach fachlichem Review in die Referenzkonfiguration übernehmen.
8. Alte Gewichte, Container-Digests und Konfigurationen weiter referenzierbar halten, soweit die Lizenz es zulässt.

Bei einem Versionswechsel von Daten und Modell ein 2×2-Experiment mit altem und neuem Modell auf altem und neuem Korpus durchführen, sofern alle Kombinationen zulässig sind. Damit wird sichtbar, ob das Ergebnis auf bessere Daten oder einen Modellwechsel zurückgeht.

### Aktualisierung ohne Verlust historischer Vergleichbarkeit

Monatlich neue Arbeiten aus arXiv, ACL Anthology, OpenReview, Fachzeitschriften, Modellkarten und offiziellen Projektreleases sichten. Geänderte Gesetzesquellen bei einem späteren Aktualitätsversprechen häufiger auf erlaubtem Weg prüfen. Jeder Bericht nennt den letzten erfolgreich verifizierten Quellenstand. Eine fehlgeschlagene Synchronisation sichtbar markieren. Kein automatisches Umschalten auf einen neuen Stand.

| Registerfeld | Beispiel oder Regel |
|---|---|
| paper_id, revision, URL | stabile DOI oder arXiv-ID samt tatsächlich geprüfter Version |
| status | Preprint, begutachtete Veröffentlichung, offizielle Dokumentation, eigener Versuch |
| claim und task | konkrete widerlegbare Aussage für genau eine Aufgabe |
| code, weights, data | getrennte Verfügbarkeit, Herkunft, Lizenz, Zugang und Hash |
| protocol_match | gleiche Population, Splits, Informationslage, Metrik und Budget? |
| reproduction | ausstehend, teilweise, reproduziert, widersprüchlich oder blockiert |
| decision | übernehmen, als Alternative behalten, erneut prüfen oder verwerfen |
| revisit | Auslöser wie neue Gewichte, neuer Datensatz, Fehlerkorrektur oder Lizenzänderung |

Die in den Fachkapiteln verlinkten arXiv-Einträge sind Forschungsbeiträge. Veröffentlichungsstatus und Reproduzierbarkeit einzeln bewerten. Eine Publikation allein garantiert weder offene Gewichte noch weiterverteilbare Daten. Alle Links sind Rechercheeinstiege. Vor einer automatisierten Pipeline Zugänglichkeit, aktuelle Nutzungsrechte und konkrete Revision je Quelle fixieren.

## 6. Betrieb und Sicherheit

### Betriebsprofile

| Profil | Bestandteile | Zweck |
|---|---|---|
| CPU lokal | Python 3.12, uv, JSONL oder SQLite, kleine Fixtures, pytest | Jede Demo ohne externe Dienste |
| Einzelne GPU | PyTorch, optional llama.cpp oder Ollama, Modellcache, lokale Messung | Forschung auf der vorhandenen 8-GB-Karte |
| Team | FastAPI, PostgreSQL, Artefaktspeicher, MLflow, OpenTelemetry, React | parallele Studien mit Rollen |
| Skalierung bei Bedarf | isolierte Worker, Queue, Object Storage, Prometheus/Grafana, später Kubernetes | unabhängige Rechen- oder Vertrauensgrenzen |

Die vorhandene Quadro RTX 4000 und RTX 3050 einzeln profilieren. VRAM nicht als automatisch gemeinsamen Speicher planen. Mit CPU-Baselines, kleinen Embeddings, 4B-Quantisierung, kurzem Kontext und Batchgröße eins beginnen. Gewichte, KV-Cache, Aktivierungen und Treiber benötigen gemeinsam Platz. Keine generelle Zusicherung, dass eine bestimmte Variante auf 8 GB läuft. Kleine 2D-Datensätze, eingefrorene Encoder, LoRA/QLoRA und Gradient Accumulation priorisieren. Größere Diffusions- und Videoläufe optional. Ein OOM bleibt im Ergebnis als Ressourcenfehler sichtbar.

**Windows und Linux.** Plattformneutrale Pfade mit pathlib, UTF-8, UTC, reproduzierbare Pfadauflösung über Konfiguration. WSL2-Daten im Linux-Dateisystem halten, wenn viele kleine Dateien gelesen werden. CPU-Vertragstests unter Windows und Ubuntu. GPU-Performance nur innerhalb einer festen Rechnerklasse vergleichen. C++20, CMake, Conan und ONNX nur bei nachweisbarem Inferenzbedarf. Bei nativer Portierung Vorverarbeitung, Eingabe- und Ausgabetensoren mit dokumentierter Toleranz vergleichen.

### Datenfluss und Bedrohungsmodell

| Risiko | Kontrolle | Nachweis |
|---|---|---|
| Datenabfluss über Traces | Positivliste für Felder, keine Rohprompts, personenbezogenen Objekte oder Medien in Telemetrie | künstliche Marker dürfen in Logs und Reports nicht auftauchen |
| Anweisungen in Quellen | Quellen als Daten, getrennte Systemregeln, keine Werkzeugrechte im Extraktor | Dokument mit fremder Handlungsanweisung ändert keine Berechtigung |
| Unsichere Modellartefakte | versionierte erlaubte Quellen, Hash und Herkunft prüfen, bevorzugt Safetensors, keine unkontrollierte Codeausführung | beschädigter Download beendet Import vor Modellstart |
| Paketverwechslung | eindeutige Paketquelle, Lockfile, freigegebene Wheels, Abhängigkeitsprüfung | unbekannter Paketlieferant wird abgelehnt |
| Fremde Medien und Archive | isolierter Decoder, keine Netzrechte, Limits für Größe, Pfade, Auflösung und Rechenzeit | defekte Datei führt zu kontrolliertem Fehler |
| Zugriff auf fremde Fälle | objektbezogene Autorisierung je Abruf, getrennte Stores, minimale Rechte | zweite Testidentität kann Fall und Artefakt nicht lesen |
| Doppelte Ausführung | eindeutiger Schlüssel, atomisches Commit, idempotenter Consumer | wiederholte Zustellung hinterlässt ein finales Ergebnis |
| Vergifteter Cache | Schlüssel enthält Schema, Daten, Rechtebereich, Modell, Code und Parameter | Rollenwechsel oder neues Modell erzwingt getrennten Eintrag |
| Testdaten im Training | isoliertes Testvolume, Hash- und Gruppenprüfung, Zugriff nur im Scorer | absichtlich überlappende ID blockiert Run |
| Fehlerhafte Freigabe | Review mit Artefaktdigest, Audit-Ereignis, unveränderliches Release | nach Änderung ist neue Freigabe nötig |

Datenklassen `public`, `synthetic-reviewed`, `restricted` und `sensitive` explizit setzen. Unbekannte Herkunft bleibt gesperrt. Sensible Verarbeitung standardmäßig deaktiviert. Für eventuelle reale Anwendungen Datenminimierung, Rechtsgrundlage, Löschkonzept, Berechtigungen, Aufbewahrung, Backup-Löschung und ggf. Datenschutz-Folgenabschätzung vorab klären. Ein pseudonymisierter Datensatz kann weiterhin personenbezogen sein. Löschbare Inhalte von unveränderlichen technischen Ereignissen trennen. Keine identifizierenden Werte in einem dauerhaften Audit-Log.

### CI/CD mit geringem Minutenverbrauch

1. **Pull Request.** Nur betroffene Pakete und deren abhängige Consumer-Suites wählen. Erst Formatting, Lint, Typen, Schema- und Importgrenzen. Dann Unit- und Property-Tests. Für gemeinsame Verträge immer alle fünf Mini-Suiten. Keine GPU, keine echten Fälle, keine externen Modellabfragen.
2. **Merge.** Wheels bauen, in frischer Umgebung installieren, CLI und API testen, Docker-Image falls relevant bauen, SBOM erzeugen und Abhängigkeiten prüfen. Ein gesonderter Job testet, dass kein lokaler Workspace-Import ein fehlendes Wheel verdeckt.
3. **Geplanter Dev-Lauf.** Auf kontrolliertem Runner bei neuen Eingaben oder Komponenten Benchmarks mit freigegebenen Entwicklungsdaten starten. Unveränderte teure Features über validierte Caches wiederverwenden. Keine unüberprüften externen Pull Requests auf privaten Runnern.
4. **Release.** Expliziter manueller Start für geschützte Holdouts, Ergebnisreview, Artefakt-Attestierung, Changelog, reproduzierbare Berichtsgenerierung. Kein automatischer Push vertraulicher Dateien. Kosten- und Laufzeitlimit setzen.
5. **Nach Release.** Rollback auf vorherige Artefaktversion testen. Geänderte Quellen und Softwarestände als neue Kandidaten behandeln. Ein geplanter Aktualisierungslauf öffnet bei Bedarf einen überprüfbaren Änderungsvorschlag.

[GitHub empfiehlt das Fixieren von Actions auf vollständige Commit-SHAs](https://docs.github.com/en/actions/reference/security/secure-use). Standardberechtigung `contents: read`, Schreib- und OIDC-Rechte nur in benötigten Releasejobs. Reusable Workflows ebenfalls unveränderlich referenzieren. Keine lang lebenden Veröffentlichungstoken in den Repos. [MLflow Dataset Tracking](https://mlflow.org/docs/latest/dataset) für Datensatzbezug nutzen, die kanonischen Manifeste dennoch im portablen Format behalten.

### Beobachtbarkeit und Wiederherstellung

Ein Trace spannt `resolve → load → preprocess → infer → score → publish` auf. Attribute sind Run-ID, Komponenten-ID, Dauer, Größenklasse und Fehlercode. Keine Falltexte in Span-Namen. Prometheus-Metriken für Queue-Länge, Versuche, Fehlerquoten, Ressourcen und Latenz, keine Fall-IDs als Labels. Im UI zwischen Datenfehler, Modellfehler, Richtlinienabbruch und Infrastrukturfehler unterscheiden.

Nur vorübergehende Netzwerkfehler mit begrenztem Backoff und Jitter erneut versuchen. Fehlerhafte Eingaben und unzulässige Operationen sofort beenden. Ist ein Modell nicht verfügbar, keinen stillen Ersatz im laufenden Benchmark verwenden. Ein expliziter Fallback ist eine eigene Variante. Wiederherstellung monatlich mit Mini-Studie aus Datenmanifest und Artefaktarchiv testen.

## 7. Umsetzungsplan und Abnahme

### Aufbau der ersten vier Epics

RK-01 bezeichnet das gemeinsame Manifest und die Ergebnisverträge. RK-02 ist der Offline-Runner mit gepaarter Auswertung. RK-04 ist die gemeinsame Interviewlogik mit fachlichen Policies. Diese Bausteine sind geplant. Bis zu ihrem Release die Verträge mit lokalen Testdoubles erproben und die Schnittstellen für beide Implementierungen prüfen.

| Epic | Voraussetzung | Liefergegenstand | Abnahme |
|---|---|---|---|
| SY-01 | RK-02 | Tabellensplits und reale Baseline | keine Zielbestandteile als Features, datumsgetrennter Test |
| SY-02 | SY-01 | Copula, CTGAN und Downstream-Vergleich | Generator sieht nur erlaubte Trainingsmenge, TRTR/TSTR separat |
| SY-03 | SY-02 | Stahlbild-Augmentation | Klassengewinn gegen gleich teures Resampling gemessen |
| SY-04 | SY-02 | Freigabeprüfung | ungeklärte Lizenz oder Kopien blockieren Datensatzexport |

### Erster Issue-Vorschlag

```yaml
id: SY-01-01
title: "Block leakage across real and synthetic partitions"
labels: [type:feature, scope:syntheticdatalab, priority:high]
module: recipe
tests:
  - test_parent
  - overlapping_groups
  - empty_partition
evidence: [test_report, fixture_manifest, limitations]
```

**Arbeitsanweisung für Coding-Agenten.** Zuerst die Fachverträge, das jeweilige Epic und die lokalen Projektregeln lesen. Einen fehlschlagenden Grenzfall schreiben, dann den kleinsten betroffenen Adapter oder Use Case ändern. Keine Referenzlabels oder Entscheidungsschwellen zur Verbesserung eines Testresultats bearbeiten. Geänderte Dateien, ausgeführte Tests, verbleibende Grenzen und Auswirkungen auf ResearchKit im Pull Request festhalten. Fachliche Annahmen als Architecture Decision Record versionieren.

### Definition of Done

- [ ] Frischer Clone startet eine dokumentierte CPU-Demo ohne privaten Schlüssel.
- [ ] Code, Modell, Daten, Split, Umgebung und Konfiguration sind versioniert.
- [ ] Baseline und Kandidat verwenden gleiche zulässige Informationen.
- [ ] Negativfälle, Abbruch, Speichergrenze und Versionsfehler sind getestet.
- [ ] Ergebnis mit Fallzahl, Streuung, Ausfällen, Hardware und Grenzen veröffentlicht oder als noch ungemessen markiert.
- [ ] Quellrechte, Modellbedingungen, Datenschutz und Freigabe der Beispieldaten dokumentiert.
- [ ] CI installiert das gebaute Paket und prüft Windows und Linux entsprechend der Unterstützungsmatrix.
- [ ] Migration und Rückfall auf die letzte funktionierende Version nachvollziehbar.
- [ ] Englisches README, Architekturdiagramm, kurze Demo, Datenkarte, Modellkarte und CITATION.cff aktuell.

### Releasebericht als Vorlage

| Variante | Protokoll und Split | n Gruppen | Primärwert und 95-%-Intervall | Δ zur Referenz | Abdeckung | p95 und VRAM | Entscheidung |
|---|---|---:|---|---|---|---|---|
| Referenz | einzutragen | – | ungemessen | – | – | – | offen |
| Kandidat | einzutragen | – | ungemessen | – | – | – | offen |

Keine erfundenen Beispielwerte als Projektergebnisse übernehmen. Für jedes veröffentlichte Ergebnis einen reproduzierbaren Aufruf und eine Ergebnisdatei verlinken.
