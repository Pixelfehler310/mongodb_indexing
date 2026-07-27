# 03 Konzept und Methodik

## Ausgearbeitete Abschnitte

- [3.1 Zielsetzung, Forschungsfrage und Hypothesen](01_Zielsetzung_Forschungsfrage_und_Hypothesen.md)
- [3.2 Versuchsdesign und Systemumgebung](02_Versuchsdesign_und_Systemumgebung.md)
- [3.3 Datensatz, Skalierungen und Szenarien](03_Datensatz_Skalierungen_und_Szenarien.md)
- [3.4 Messmethodik und Auswertungsregeln](04_Messmethodik_und_Auswertungsregeln.md)

## Zweck des Kapitels

- Forschungsdesign, Messaufbau und Validitätsstrategie erklären.

## Zentrale Argumente

- Die Arbeit nutzt einen kontrollierten, reproduzierbaren In-Database-Benchmark.
- Aussagekraft entsteht durch wiederholte Messungen, feste Skalen, deterministische Daten und strukturelle Explain-Metriken.

## Detaillierte Stichpunkte

- Datensatz: synthetischer E-Commerce-Katalog mit gewichteten Kategorien und Tags, Seed `42`, `isActive` ungefähr 80/20.
- Skalen: 10.000, 100.000, 500.000 Dokumente; `tiny` nur für Smoke/CI, nicht als Hauptevidenz.
- Szenarien: A Kategorie, B Kategorie plus Aktiv plus Sortierung, C1/C2 Tag-Suche mit unterschiedlicher Selektivität, D aktiver Produkt-Lookup.
- Strategiepaarung: zwölf fokussierte Vergleiche; unter anderem Baseline vs. Single Field, Baseline vs. Bad Compound vs. ESR und Full vs. Partial Product-ID-Index.
- Messverfahren: `explain("executionStats")`, 2 Warmups, 5 Wiederholungen im Seminarprofil.
- Primäre Metriken: `totalDocsExamined`, `totalKeysExamined`, `nReturned`, `hasSortStage`, Laufzeit-Median.
- Reproduzierbarkeit: Manifest mit MongoDB-/Python-/Paketversionen, Plattform, CPU-Anzahl, Git-Status, Seed, Profil, Docker-Limits und Artefaktpfaden.
- Erweiterte Evidenz: Median, Quartile/IQR, Indexgröße und Indexerstellungsdauer; Write-Workloads bleiben außerhalb des Untersuchungsumfangs.

## Projekt- und Results-Bezug

- Umsetzung in `benchmark/profiles.py`, `benchmark/runner.py`, `benchmark/metrics.py`.
- `results.md` nutzt genau diese Methodik zur Interpretation.

## Mögliche Abbildungen und Tabellen

- Tabelle: Skalen und Dokumentzahlen.
- Tabelle: Szenario-Strategie-Matrix.
- Ablaufdiagramm: Reset - Seed - Index anwenden - Warmup - Explain - Parse - Artefakte.

## Quellen, zu prüfen

- Jain, *The Art of Computer Systems Performance Analysis*, 1991.
- Wohlin et al., *Experimentation in Software Engineering*, 2012.
- Cooper et al., „Benchmarking Cloud Serving Systems with YCSB“, SoCC 2010.
- MongoDB Manual: `explain` and execution statistics.

## Belegpflicht / TODO

- Erledigt: finaler Run mit deklarierten 2 CPUs und 2 GB RAM; Host- und Paketdaten stehen im Manifest.
- Erledigt: Median, IQR und Strukturmetriken werden gemeinsam ausgewertet; Laufzeit allein gilt nicht als ausreichender Beleg.
