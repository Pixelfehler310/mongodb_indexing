# 06 Diskussion

## Ausgearbeitete Abschnitte

- [6.1 Übergreifende Interpretation](01_Uebergreifende_Interpretation.md)
- [6.2 Limitationen und Validitätsbedrohungen](02_Limitationen_und_Validitaetsbedrohungen.md)
- [6.3 Zwischenfazit](03_Zwischenfazit.md)

## Zweck des Kapitels

- Befunde einordnen, Grenzen der Untersuchung offenlegen und praktische Konsequenzen ableiten.

## Zentrale Argumente

- Die zentrale Lehre ist nicht „Indexe machen schneller“, sondern „Indexe müssen zur Query Shape und Datenverteilung passen“.
- Strukturmetriken liefern robustere Evidenz als einzelne Laufzeiten.
- Das Benchmark-Lab ist für Lern- und Seminarzwecke geeignet, aber kein Produktionsbenchmark.

## Detaillierte Stichpunkte

- Validität: synthetische Daten ermöglichen Kontrolle, bilden aber reale Produktkataloge nur approximativ ab.
- Interne Validität: deterministischer Seed, Warmups, Wiederholungen und Manifest stärken Nachvollziehbarkeit.
- Externe Validität: Einzelinstanz, Docker, lokale Maschine, keine Cluster-/Replica-Set-Effekte.
- Konstruktvalidität: `totalDocsExamined`, `totalKeysExamined`, `hasSortStage` messen Datenbankarbeit besser als nur Latenz.
- Limitation: Write-/Update-Kosten werden nicht als eigener Workload gemessen; Indexgröße und Erstellungsdauer liegen dagegen als ergänzende Messwerte vor.
- Szenario C1/C2 isoliert Selektivität: ein korrekt genutzter Index ist beim häufigen Tag langsamer und beim selektiveren Tag deutlich schneller.
- Szenario D trennt Lookup-Effizienz und Partial-Index-Vorteil: Full und Partial sind strukturell gleich präzise, der partielle Index ist aber rund 19,9 % kleiner.
- Praktische Konsequenz: Indexdesign sollte mit konkreten Abfragen, Kardinalitäten und Explain-Auswertung validiert werden.

## Projekt- und Results-Bezug

- Risiken sind bereits in `concept/07_acceptance_risks_open_questions.md` angelegt und können übernommen werden.

## Mögliche Abbildungen und Tabellen

- Tabelle: Limitation, Auswirkung, mögliche Mitigation.
- Kurzer Vergleich: theoretische Erwartung vs. beobachtetes Ergebnis.

## Quellen, zu prüfen

- Sadalage/Fowler, *NoSQL Distilled*, 2012.
- Stonebraker, „SQL databases v. NoSQL databases“, CACM 2010, falls passend.
- MongoDB Manual: Indexing Strategies and Performance Considerations.

## Belegpflicht / TODO

- TODO: Aussagen zu Produktionsübertragbarkeit vorsichtig formulieren.
- Write-/Update-Trade-offs weiterhin mit Literatur belegen; aus der einmaligen Indexerstellungsdauer keine allgemeine Write-Performance ableiten.
