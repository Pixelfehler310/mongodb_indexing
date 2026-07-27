# 05 Evaluation und Ergebnisse

## Ausgearbeitete Abschnitte

- [5.1 Ergebnisbasis und Darstellungsregel](01_Ergebnisbasis_und_Darstellungsregel.md)
- [5.2 H1: Single-Field-Index](02_H1_Single_Field_Index.md)
- [5.3 H2: Feldreihenfolge bei Compound-Indexes](03_H2_Compound_Index_und_ESR.md)
- [5.4 H3: Multikey-Index und Selektivität](04_H3_Multikey_Index_und_Selektivitaet.md)
- [5.5 H4: Vollständiger und partieller Index](05_H4_Vollstaendiger_und_Partieller_Index.md)
- [5.6 Verdichtete Hypothesenübersicht](06_Verdichtete_Hypothesenuebersicht.md)

## Zweck des Kapitels

- Empirische Ergebnisse darstellen und anhand der Theorie interpretieren.

## Zentrale Argumente

- Gut passende Indexe reduzieren strukturelle Arbeit deutlich.
- Falsch angeordnete Compound-Indexe können schlechter sein als Baseline.
- Geringe Selektivität begrenzt den praktischen Nutzen eines korrekten Indexes.

## Detaillierte Stichpunkte

- Datenbasis: `results.md` plus `summary_by_scenario.csv` aus Run `2026-07-24_125640_942965_seminar_0ef8d0a0`.
- Szenario A: `category: "Sports"`; Single Field reduziert bei 500k Dokumenten `totalDocsExamined` von 500.000 auf 90.288 und den Laufzeitmedian von 80 ms auf 50 ms.
- Szenario B: Baseline scannt und sortiert; der schlechte Compound Index untersucht 500.000 Keys und Docs und steigt auf 642 ms; ESR reduziert auf 71.564 Docs/Keys und 76 ms.
- Szenario C1: `outdoor` trifft 53,9 %; Multikey reduziert Docs, ist mit 144 ms aber langsamer als die Baseline mit 109 ms.
- Szenario C2: `limited` trifft 19,9 %; Multikey reduziert auf 99.602 Docs/Keys und senkt den Median von 114 ms auf 59 ms.
- Szenario D: Full und Partial Index erreichen 1 Key, 1 Doc, 1 Result und <1 ms; der Partial Index ist mit 17,27 MiB rund 19,9 % kleiner als der Full Index mit 21,56 MiB.
- Gesamtmuster: `docs_examined_per_returned` nahe 1 ist überzeugender als reine Zeitwerte.

## Projekt- und Results-Bezug

- `results.md` als interpretativer Leittext; CSV als Zahlenbasis.
- Charts: `laufzeit_uebersicht`, `single_field_effizienz`, `esr_vergleich`, `multikey_selektivitaet` und `partial_index_vergleich`, jeweils als PNG und SVG.

## Mögliche Abbildungen und Tabellen

- Pro Szenario eine kompakte Ergebnistabelle.
- Abbildung zur Laufzeit je Skala.
- Balkendiagramm `docs_examined_per_returned`.

## Quellen, zu prüfen

- Jain, Performance Analysis, 1991.
- MongoDB Manual: Explain Results, Query Plans, Index Use.
- Georges/Buytaert/Eeckhout, „Statistically Rigorous Java Performance Evaluation“, 2007, als methodischer Vergleich zu Messvarianz.

## Belegpflicht / TODO

- Erledigt: Zahlen wurden aus dem finalen Summary-CSV und den Indexbeobachtungen übernommen.
- Weiterhin beachten: Laufzeitwerte nicht überinterpretieren; Docker-/Hosteinfluss explizit nennen.
