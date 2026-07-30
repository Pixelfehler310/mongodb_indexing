# 00 Overview - Projektanalyse und Arbeitsnotizen

## Zweck des Abschnitts

- Arbeitsordner für die Ableitung der Seminarstruktur aus dem bestehenden Projekt.
- Nicht zwingend eigenes Kapitel der finalen Arbeit; eher Orientierungs- und Kontrollabschnitt.

## Gesamtwortbudget

| Teil der Arbeit | Zugeordnete Kapitel | Zielrahmen |
|---|---|---:|
| Einleitung | Kapitel 1 | ca. 400 Wörter |
| Theorie und Forschungsstand | Kapitel 2 | 1.020-1.200 Wörter |
| Untersuchungsdesign und Umsetzung | Kapitel 3 | 700-850 Wörter |
| Ergebnisse, Evaluation und Diskussion | Kapitel 4 | 1.250-1.400 Wörter |
| Schluss und Fazit | Kapitel 5 | ca. 400 Wörter |
| **Gesamt** | Kapitel 1-5 | **ca. 3.800-4.250 Wörter; Zielwert rund 4.000 Wörter** |

Kapitel 3 und 4 bilden gemeinsam den Hauptteil. Innerhalb ihrer Einzelspannen wird ein gemeinsamer Umfang von etwa 2.000-2.200 Wörtern angestrebt.

- Der Hauptteil bleibt der zahlenmäßig stärkste Block und umfasst ungefähr die Hälfte der Arbeit.
- Der Theorieblock ist auf unmittelbar benötigte Begriffe und Erklärungsmodelle begrenzt.
- Projektdaten, konkrete Indexdefinitionen, Messaufbau, Ergebnisse und Diskussion werden nicht in den Theorieumfang eingerechnet.

## Zentrale Beobachtungen

- Das Projekt ist bereits als reproduzierbares Benchmark-Lab angelegt, nicht als einmaliges Skript.
- Architektur folgt klaren Verantwortlichkeiten: `data`, `indexes`, `scenarios`, `benchmark`, `visualize`, `db`, `cli`.
- Die Ergebnisse sind auf Explain-Metriken gestützt, wodurch die Argumentation wissenschaftlicher wird als eine reine Laufzeitmessung.

## Inhaltliche Stichpunkte

- Praktische Artefakte: `manifest.json`, raw Explain JSON, `results.csv`, `summary_by_scenario.csv`, PNG-Charts, Dashboard und Markdown Summary.
- Seminar-Run: `2026-07-24_125640_942965_seminar_0ef8d0a0`, Status `success`, MongoDB `8.2.11`, Seed `42`, Skalen small/medium/large, 2 Warmups, 5 Wiederholungen.
- TDD-/Qualitätsbezug: 37 bestandene Unit-, Integrations- und E2E-Tests für Registry, Szenarien, Explain-Parser, Metriken, Artefakte und Visualisierung.

## Projekt- und Results-Bezug

- `results.md` interpretiert vier Szenarien A-D und sollte im Evaluationskapitel verdichtet, nicht einfach kopiert werden.
- Die im Manifest genannte Python-Version und lokale Umgebung werden in Abschnitt 3.4 dokumentiert.

## Mögliche Abbildungen und Tabellen

- Tabelle: Projektmodule und wissenschaftliche Funktion.
- Tabelle: Szenario-Strategie-Matrix aus `benchmark/profiles.py`.

## Quellen und Belege

- Repo-interne Quellen: `README.md`, `concept/*.md`, `results.md`, `artifacts/.../manifest.json`.
- Wissenschaftliche Quellen werden kapitelweise ergänzt und als „zu prüfen“ markiert.
