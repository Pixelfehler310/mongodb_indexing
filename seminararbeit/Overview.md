# Seminararbeit - Gesamtüberblick

## Vorgeschlagener Titel

- **Empirische Untersuchung von MongoDB-Indizierungsstrategien zur Abfrageoptimierung in einem synthetischen E-Commerce-Produktkatalog**

## Thema und Zielsetzung

- Untersuchung, wie verschiedene MongoDB-Indexstrategien die Abfrageeffizienz bei wachsender Datenmenge beeinflussen.
- Praktischer Kern: das Projekt `mongodb-indexing-lab` als reproduzierbares Benchmark-Lab mit Docker-MongoDB, Python-CLI, deterministischer Datengenerierung, Index-Registry, Query-Szenarien, Explain-Auswertung und Visualisierung.
- Forschungsfrage: **Wie wirken sich Single-Field-, Compound-/ESR-, Multikey- und Partial-Indexes auf strukturelle MongoDB-Explain-Metriken und Laufzeiten aus, und welche Grenzen zeigen sich bei wenig selektiven Abfragen?**

## Grobe Argumentationslinie

- Problem: Dokumentdatenbanken erlauben flexible Datenmodelle, benötigen aber passende Indexe, damit typische Shop-Abfragen nicht in teuren Collection Scans enden.
- Theorie: Dokumentdatenbanken, B-Tree-Zugriffspfade, Selektivität, Indexstrategien und Explain-Metriken erklären erwartbare Effekte.
- Untersuchungsdesign und Umsetzung: kontrollierter In-Database-Vergleich, synthetischer Katalog, feste Skalierungen, Benchmark-Pipeline, Warmups, Wiederholungen und gespeicherte Artefakte.
- Ergebnisse, Evaluation und Diskussion: Messwerte zunächst berichten, Strategien vergleichen, mit Query Shape und Selektivität erklären und anschließend die Übertragbarkeit begrenzen.
- Fazit: Forschungsfrage direkt beantworten, wichtigste Einschränkungen verdichten und Erweiterungen benennen.

## Gliederung und Wortverteilung für ca. 4000 Wörter

- `01_Einleitung` - ca. 400 Wörter: Relevanz, Forschungsfrage, kurzer Methodenüberblick und Aufbau.
- `02_Theoretischer_Hintergrund` - 1.020-1.200 Wörter: notwendige Begriffe und Forschungsstand.
- `03_Untersuchungsdesign_und_Umsetzung` - 700-850 Wörter: Forschungsdesign, Daten, Szenarien, Pipeline, Messverfahren und Reproduzierbarkeit.
- `04_Ergebnisse_Evaluation_und_Diskussion` - 1.250-1.400 Wörter: Szenarioergebnisse, Strategievergleich, theoretische Einordnung und Limitationen.
- `05_Fazit_und_Ausblick` - ca. 400 Wörter: direkte Antwort auf die Forschungsfrage und Ausblick.
- `08_Quellen_und_Notizen` - nicht als Haupttext gezählt: Literaturverwaltung, TODOs, Belegstellen.

## Einbindung von Projekt und `results.md`

- Projekt dient als empirischer Anwendungsfall, nicht nur als Implementierungsanhang.
- `README.md`, `concept/`, Quellcode und Tests begründen Methodik und technische Entscheidungen.
- `results.md` liefert die narrative Ergebnisinterpretation; `summary_by_scenario.csv` liefert die belegbaren Zahlen.
- Abbildungen können direkt aus `artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/` übernommen werden.
