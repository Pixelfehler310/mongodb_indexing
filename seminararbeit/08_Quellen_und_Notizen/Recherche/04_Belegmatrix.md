# Belegmatrix

Die Matrix trennt externe Literaturbelege von den eigenen empirischen Ergebnissen. Zahlen des Benchmark-Runs werden aus `results.md`, `manifest.json` und `summary_by_scenario.csv` belegt, nicht aus externer Literatur.

| ID | Kapitel | Belegpflichtige Aussage | Geeignete Quellen | Fundstelle/Status |
| --- | --- | --- | --- | --- |
| B01 | 1, 2 | Dokumentdatenbanken verwenden ein flexibles Dokumentmodell; Systemeigenschaften müssen zum Workload passen. | S10, S11, S12 | Volltextkapitel zum Dokumentmodell vor Einbau markieren; nur paraphrasieren |
| B02 | 2 | B-Trees sind geordnete, balancierte Zugriffstrukturen für große Datenbestände. | S01, S02, S03, S04 | S01/S02 gesamter Grundlagenbeitrag; genaue Seite für Direktzitat nicht freigegeben |
| B03 | 2 | MongoDB verwendet B-Tree-Indexe. | S22, ergänzt durch S01–S03 | S22, Abschnitt `Details`; technische Produkteigenschaft |
| B04 | 2, 4 | Ohne geeigneten Index muss MongoDB Dokumente über einen Collection Scan prüfen; ein Index kann die geprüfte Dokumentmenge begrenzen. | S22, S26 | S22 Einleitung/Details; S26 Abschnitte `Collection Scan` und `executionStats` |
| B05 | 2, 4 | `COLLSCAN` und `IXSCAN` sind Planstufen mit unterschiedlichem Zugriffspfad. | S05, S06, S26, S28 | MongoDB-spezifisch S26 und S28; allgemeine Zugriffspfadtheorie S05/S06 |
| B06 | 2, 4 | Selektivität und Kardinalität beeinflussen Kosten, Planwahl und praktischen Indexnutzen. | S06, S07, S08, S09, S20, S23, S28 | MongoDB-spezifisch S23/S28; allgemeine wissenschaftliche Absicherung S06–S09/S20 |
| B07 | 2, 4 | Die Reihenfolge zusammengesetzter Schlüssel beeinflusst nutzbare Präfixe, Filterung und Sortierung. | S03, S06, S23 | S23 Abschnitte `Equality`, `Sort`, `Range`; S03 für allgemeine Technik |
| B08 | 2, 4 | Für die Projektquery stehen Equality-Felder vor dem Sortierfeld; ESR ist eine Guideline mit ERS-Ausnahme. | S23 | S23 Einleitung und Abschnitte `Sort`/`Range`; nicht als universelles Gesetz formulieren |
| B09 | 2, 4 | Multikey-Indexe indexieren Arraywerte und werden bei Arrayfeldern automatisch verwendet. | S24 | S24 Einleitung und `Details`; keine pauschale Laufzeitgarantie ableiten |
| B10 | 2, 4 | Partial Indexes enthalten nur Dokumente des Filterausdrucks; die Query muss eine kompatible Bedingung enthalten. | S25 | S25 Abschnitte `Create a Partial Index` und `Query Coverage` |
| B11 | 2, 4 | Zusätzliche Indexe verursachen Speicher- und Write-/Maintenance-Kosten. | S03, S20, S22, S25 | S22 Einleitung; S25 Einleitung; Fachbuchseiten vor Einbau prüfen |
| B12 | 2, 3, 4 | `totalDocsExamined`, `totalKeysExamined`, `nReturned` und `executionTimeMillis` haben definierte Bedeutungen. | S26 | S26 Abschnitt `executionStats` und Felddefinitionen |
| B13 | 3, 4 | Explain-Laufzeit allein ist kein stabiler oder vollständiger Performancebeleg. | S13, S16, S17, S18, S21, S26 | S26 Feldbeschreibung `executionTimeMillis`; Methodenbelege S13/S16–S18/S21 |
| B14 | 3 | Wiederholungen, kontrollierte Bedingungen und dokumentierte Konfiguration stärken Nachvollziehbarkeit. | S13, S14, S15, S18, S21 | Methodische Kernaussagen; genaue Buchseiten vor finaler Textfassung prüfen |
| B15 | 3 | Warmups können Zustands-/Cacheeffekte reduzieren, garantieren aber keinen universellen steady state. | S16, S18; K38 nur Reserve | Nur vorsichtig übertragen; MongoDB/Python sind keine JIT-Java-VM |
| B16 | 3, 4 | Median, Min/Max und strukturelle Metriken vermeiden eine Überinterpretation einzelner Zeitmessungen. | S13, S16, S18, S21, S26 | Projekt verwendet Median; Literatur begründet Streuungs- und Unsicherheitsbericht |
| B17 | 3, 4 | Synthetische Daten verbessern Kontrolle, begrenzen aber externe Validität. | S14, S15, S21 | Validitäts- und Benchmarkabschnitte; als methodische Einordnung paraphrasieren |
| B18 | 3 | Modulare Verantwortlichkeiten und explizite Artefakte unterstützen Wartbarkeit und Nachvollziehbarkeit. | S19 sowie Repository-Quellcode | S19 als Architekturgrundlage; konkrete Behauptung direkt am Projekt belegen |
| B19 | 3 | PyMongo kann den MongoDB-`explain`-Command über `Database.command()` senden. | S27 sowie `benchmark/explain.py` | S27 API-Abschnitt `Database.command`; konkrete Implementierung intern |
| B20 | 4 | Ergebnisse der Szenarien A–D stammen aus dem Run `2026-07-24_125640_942965_seminar_0ef8d0a0`. | interne Artefakte | `manifest.json`, `summary_by_scenario.csv`, `index_observations.csv`, `results.md`; keine externe Quelle nötig |
| B21 | 4 | Ein verwendeter Index ist nicht automatisch schneller; Query Shape, Treffermenge und Zusatzarbeit sind entscheidend. | S06–S09, S20, S22, S26, S28 plus eigenes Szenario C | S28 belegt das Prinzip direkt für MongoDB; konkrete Latenzdifferenz des Projekts ausschließlich intern belegen |
| B22 | 4 | Einzelinstanz, Docker-/Hosteinfluss und die fehlende empirische Write-/Update-Workload begrenzen die Übertragbarkeit. | S13, S14, S17, S18, S21 | Indexgröße und Erstellungsdauer wurden ergänzend gemessen; keine Produktionsgeneralisation |
| B23 | 2 | MongoDB bewertet konkurrierende Ausführungspläne während einer kurzen Round-Robin-Testphase und kann den Gewinner für dieselbe Query Shape im Plan Cache wiederverwenden. | S28 | S. 99–103; der Beitrag untersucht MongoDB 7.0.1, daher Mechanismus nicht ohne Versionsbeleg auf spätere Versionen ausweiten |

## Offene Fundstellenarbeit vor dem Schreiben

- Für Buchquellen S04, S11–S14 und S19–S20 müssen aus der tatsächlich verwendeten Ausgabe Kapitel- und Seitenangaben ergänzt werden, sobald Textpassagen übernommen oder eng paraphrasiert werden.
- Für wissenschaftliche Artikel sind Seitenbereiche bibliografisch verifiziert; einzelne Satzfundstellen werden erst bei der Formulierung des Fließtexts markiert.
- Für technische Dokumentation werden Abschnittsüberschriften und Abrufdatum verwendet. Die URLs sind versioniert, soweit MongoDB einen v8.0-Pfad anbietet.
- Keine Quelle in dieser Matrix ist damit automatisch für ein Direktzitat freigegeben.
