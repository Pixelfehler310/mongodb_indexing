# 04 Praktische Umsetzung

## Ausgearbeitete Abschnitte

- [4.1 Architektur der Benchmark-Pipeline](01_Architektur_der_Benchmark_Pipeline.md)
- [4.2 Artefakte, Reproduzierbarkeit und Qualitätssicherung](02_Artefakte_Reproduzierbarkeit_und_Qualitaetssicherung.md)

## Zweck des Kapitels

- Beschreiben, wie das Benchmark-Konzept technisch realisiert wurde.

## Zentrale Argumente

- Die modulare Architektur unterstützt Nachvollziehbarkeit und Wiederholbarkeit.
- Die CLI macht den empirischen Teil reproduzierbar und trennt Datenerzeugung, Indexwahl, Messung und Visualisierung.

## Detaillierte Stichpunkte

- Paket `mongodb_indexing_lab` mit Entry Point über `python -m mongodb_indexing_lab`.
- `config.py`: Einstellungen für Mongo URI, Datenbank, Collection, Seed, Batchgröße und Artefaktroot.
- `data/factory.py` und `data/seed.py`: deterministische Produktgenerierung, Batch Inserts, Verteilungszusammenfassung.
- `indexes/registry.py`: unveränderliche Strategiedefinitionen mit Namen, Keys und Partial Filter.
- `scenarios/queries.py`: Query Shapes; die aktive `productId` wird einmal nach dem Seeding aufgelöst und für alle Strategien wiederverwendet.
- `benchmark/runner.py`: orchestriert Skalen, Strategien, Warmups, Wiederholungen, Ergebnisgleichheit, Raw Explain, Indexbeobachtungen und Metriken.
- `benchmark/explain.py`: rekursive Extraktion von Sort Stage und Indexnamen, tolerant gegenüber Explain-Strukturvarianten.
- `benchmark/analysis.py`: zentrale Aggregation und explizite Bewertung der Hypothesen H1 bis H4.
- `visualize/charts.py`: erzeugt deutsche, paper-taugliche PNG- und SVG-Abbildungen; das Plotly-Dashboard bleibt vollständig offline nutzbar.
- Qualität: 37 bestandene Unit-, Integrations- und E2E-Tests; direkter Smoke- und Seminar-Run erfolgreich.

## Projekt- und Results-Bezug

- Implementierungsentscheidungen ermöglichen, dass `results.md` direkt auf gespeicherte Artefakte statt auf manuelle Beobachtungen verweist.

## Mögliche Abbildungen und Tabellen

- Architekturdiagramm der Module.
- Codeausschnitt: `SCENARIO_STRATEGY_MATRIX`.
- Tabelle: Artefaktstruktur je Benchmark-Run.

## Quellen, zu prüfen

- Bass/Clements/Kazman, *Software Architecture in Practice*, aktuelle Auflage.
- Chodorow, *MongoDB: The Definitive Guide*, aktuelle Auflage.
- PyMongo Documentation und MongoDB Docker Documentation.

## Belegpflicht / TODO

- Erledigt am 24.07.2026: vollständige Testsuite mit MongoDB erneut ausgeführt.
- Versionen werden automatisch im Manifest festgehalten.
