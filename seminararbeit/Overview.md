# Seminararbeit - Gesamtüberblick

## Vorgeschlagener Titel

- **Empirische Untersuchung von MongoDB-Indizierungsstrategien zur Abfrageoptimierung in einem synthetischen E-Commerce-Produktkatalog**

## Thema und Zielsetzung

- Untersuchung, wie verschiedene MongoDB-Indexstrategien die Abfrageeffizienz bei wachsender Datenmenge beeinflussen.
- Praktischer Kern: das Projekt `mongodb-indexing-lab` als reproduzierbares Benchmark-Lab mit Docker-MongoDB, Python-CLI, deterministischer Datengenerierung, Index-Registry, Query-Szenarien, Explain-Auswertung und Visualisierung.
- Forschungsfrage: **Wie wirken sich Single-Field-, Compound-/ESR-, Multikey- und Partial-Indexes auf strukturelle MongoDB-Explain-Metriken und Laufzeiten aus, und welche Grenzen zeigen sich bei wenig selektiven Abfragen?**

## Grobe Argumentationslinie

- Problem: Dokumentdatenbanken erlauben flexible Datenmodelle, benötigen aber passende Indexe, damit typische Shop-Abfragen nicht in teuren Collection Scans enden.
- Theorie: B-Tree-artige Indexstrukturen, Selektivität, Compound-Index-Reihenfolge, Multikey-Indexe, Partial-Indexe und Query-Planner-Verhalten erklären erwartbare Effekte.
- Methodik: kontrollierter In-Database-Vergleich innerhalb einer MongoDB-Instanz, synthetischer Katalog, feste Skalierungen 10k/100k/500k, Warmups, fünf Wiederholungen, primäre Metriken aus `explain("executionStats")`.
- Umsetzung: CLI-Projekt mit getrennten Modulen für Daten, Indexe, Szenarien, Benchmarking, Artefakte und Visualisierung.
- Evaluation: `results.md` und `artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0` zeigen klare Effekte bei Single Field, ESR und Partial Index; Multikey zeigt wegen hoher `outdoor`-Häufigkeit eine wichtige Einschränkung.
- Diskussion: Ergebnisse sind aussagekräftig für Query-Shape-Index-Passung, aber limitiert durch synthetische Daten, Einzelinstanz, Host-/Docker-Einflüsse und die fehlende empirische Write-/Update-Workload.

## Gliederung und Wortverteilung für ca. 4000 Wörter

- `01_Einleitung` - ca. 500 Wörter: Problem, Motivation, Forschungsfrage, Beitrag des praktischen Projekts.
- `02_Theoretischer_Hintergrund` - ca. 1.000 Wörter: Dokumentdatenbanken, MongoDB-Indexe, B-Tree, Selektivität, ESR, Explain-Metriken.
- `03_Konzept_und_Methodik` - ca. 600 Wörter: Forschungsdesign, Datensatz, Szenarien, Profile, Metriken, Reproduzierbarkeit.
- `04_Praktische_Umsetzung` - ca. 250 Wörter: Architektur, Python-CLI, Artefakte, Tests und Visualisierung.
- `05_Evaluation_und_Ergebnisse` - ca. 750 Wörter: Auswertung der vier Hypothesen anhand des finalen Referenzlaufs.
- `06_Diskussion` - ca. 400 Wörter: Interpretation, Limitationen, Validität und Trade-offs.
- `07_Fazit_und_Ausblick` - ca. 500 Wörter: Antwort auf Forschungsfrage, wichtigste Befunde, mögliche Erweiterungen.
- `08_Quellen_und_Notizen` - nicht als Haupttext gezählt: Literaturverwaltung, TODOs, Belegstellen.

## Einbindung von Projekt und `results.md`

- Projekt dient als empirischer Anwendungsfall, nicht nur als Implementierungsanhang.
- `README.md`, `concept/`, Quellcode und Tests begründen Methodik und technische Entscheidungen.
- `results.md` liefert die narrative Ergebnisinterpretation; `summary_by_scenario.csv` liefert die belegbaren Zahlen.
- Abbildungen können direkt aus `artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/` übernommen werden.
