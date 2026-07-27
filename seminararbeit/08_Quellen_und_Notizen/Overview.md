# 08 Quellen und Notizen

## Aktueller Recherchestand

Die strukturierte wissenschaftliche Recherche liegt im Unterordner [`Recherche`](Recherche/00_Rechercheplan.md). Der Stand vom 20.07.2026 umfasst 40 geprüfte Kandidaten, 27 ausgewählte Quellen, eine Belegmatrix, Quellensteckbriefe, BibTeX-Daten und ein separates Prüfprotokoll für mögliche Direktzitate.

Die nachfolgende vorläufige Quellenliste bleibt als ursprüngliche Arbeitsnotiz erhalten. Verbindlich für die weitere Arbeit sind die geprüften Datensätze im Rechercheordner.

## Zweck des Abschnitts

- Sammelstelle für Literatur, Belegstellen und offene Prüfaufgaben.
- Nicht als Fließtextkapitel verwenden, sondern als Arbeitsgrundlage.

## Vorläufige Quellenliste, zu prüfen

- Bayer, R.; McCreight, E. (1972): „Organization and Maintenance of Large Ordered Indexes“.
- Comer, D. (1979): „The Ubiquitous B-Tree“, ACM Computing Surveys.
- Graefe, G. (2011): „Modern B-Tree Techniques“.
- Kleppmann, M. (2017): *Designing Data-Intensive Applications*.
- Jain, R. (1991): *The Art of Computer Systems Performance Analysis*.
- Wohlin, C. et al. (2012): *Experimentation in Software Engineering*.
- Cooper, B. F. et al. (2010): „Benchmarking Cloud Serving Systems with YCSB“.
- Bass, L.; Clements, P.; Kazman, R.: *Software Architecture in Practice*, Auflage prüfen.
- Sadalage, P.; Fowler, M. (2012): *NoSQL Distilled*.
- MongoDB Manual: Indexes, Compound Indexes, Multikey Indexes, Partial Indexes, Explain Results.
- PyMongo Documentation: Client, command execution, API details.

## Repo-interne Belegstellen

- `README.md`: Ziel, Quick Start, Profile, Artefaktstruktur.
- `concept/03_architecture_and_data_contracts.md`: Datenmodell, Skalen, Index- und Szenarioverträge.
- `concept/05_benchmark_run_profiles.md`: Seminarprofil, Warmups, Wiederholungen.
- `src/mongodb_indexing_lab/indexes/registry.py`: konkrete Indexdefinitionen.
- `src/mongodb_indexing_lab/scenarios/queries.py`: konkrete Query Shapes.
- `src/mongodb_indexing_lab/benchmark/runner.py`: Messablauf.
- `results.md`: Ergebnisinterpretation.
- `artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/metrics/summary_by_scenario.csv`: Zahlenbasis.

## Offene TODOs

- TODO: Literaturdaten im finalen Zitierstil vereinheitlichen.
- TODO: Die mit `UNCHECKED` markierten Fundstellen vor der finalen Abgabe am Original prüfen.
