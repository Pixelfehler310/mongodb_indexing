# Quellensteckbriefe der Endauswahl

Stand: 20.07.2026. Die IDs entsprechen `02_Kandidatenmatrix.csv` und `literatur.bib`.

## B-Tree- und Indexgrundlagen

### S01 – Bayer und McCreight (1972)

- **Nachweis:** *Acta Informatica* 1(3), 173–189. DOI: [10.1007/BF00288683](https://doi.org/10.1007/BF00288683).
- **Nutzen:** Primärarbeit zur Organisation und Pflege großer geordneter Indexstrukturen; historischer Ausgangspunkt für die B-Tree-Erklärung.
- **Grenze:** Erklärt keine MongoDB-spezifische Implementierung. Diese wird separat durch S22 belegt.

### S02 – Comer (1979)

- **Nachweis:** *ACM Computing Surveys* 11(2), 121–137. DOI: [10.1145/356770.356776](https://doi.org/10.1145/356770.356776).
- **Nutzen:** Peer-reviewter Überblick zu B-Trees, B+-Trees, Varianten und Kosten; geeignet als zweite unabhängige Theoriequelle.
- **Grenze:** Historische Speicherannahmen müssen vorsichtig auf moderne Systeme übertragen werden.

### S03 – Graefe (2011)

- **Nachweis:** *Foundations and Trends in Databases* 3(4), 203–402. DOI: [10.1561/1900000028](https://doi.org/10.1561/1900000028).
- **Nutzen:** Moderner Überblick über B-Tree-Techniken, Query-Verarbeitung, Wartung und Trade-offs.
- **Grenze:** Breites Referenzwerk; für konkrete Aussagen muss der passende Abschnitt im Volltext markiert werden.

### S04 – Silberschatz, Korth und Sudarshan (2019)

- **Nachweis:** *Database System Concepts*, 7. Auflage, McGraw-Hill. ISBN 978-0-07-802215-9. [Verlags-/Buchseite](https://www.db-book.com/).
- **Nutzen:** Wissenschaftliches Lehrbuch für Indexstrukturen, Zugriffspfade, Query-Verarbeitung und grundlegende Kostenmodelle.
- **Grenze:** Kein MongoDB-spezifischer Beleg; Kapitel und Seiten müssen vor Verwendung aus der verfügbaren Ausgabe entnommen werden.

### S05 – Graefe (1993)

- **Nachweis:** *ACM Computing Surveys* 25(2), 73–170. DOI: [10.1145/152610.152611](https://doi.org/10.1145/152610.152611).
- **Nutzen:** Umfassender Survey physischer Query-Ausführung, insbesondere Scans, Sortierung und Zugriffsmethoden.
- **Grenze:** Relationaler Schwerpunkt; verwendet wird nur die systemübergreifende Theorie physischer Operatoren.

## Query-Optimierung, Selektivität und Kardinalität

### S06 – Selinger et al. (1979)

- **Nachweis:** *Proceedings of ACM SIGMOD 1979*, 23–34. DOI: [10.1145/582095.582099](https://doi.org/10.1145/582095.582099); zusätzlich über [IBM Research](https://research.ibm.com/publications/access-path-selection-in-a-relational-database-management-system) geprüft.
- **Nutzen:** Primärarbeit zur kostenbasierten Auswahl von Zugriffspfaden und zur Rolle von Statistiken.
- **Grenze:** System R und relationales Modell; die allgemeine Optimizer-Logik wird nicht als interne MongoDB-Implementierung ausgegeben.

### S07 – Chaudhuri (1998)

- **Nachweis:** *Proceedings of PODS 1998*, 34–43. DOI: [10.1145/275487.275492](https://doi.org/10.1145/275487.275492).
- **Nutzen:** Kompakter, peer-reviewter Überblick zu Kostenmodellen, Kardinalitätsschätzung und Planraum.
- **Grenze:** Relationaler Fokus; dient der allgemeinen Erklärung von Query-Optimierung.

### S08 – Ioannidis und Christodoulakis (1991)

- **Nachweis:** *Proceedings of ACM SIGMOD 1991*, 268–277. DOI: [10.1145/115790.115835](https://doi.org/10.1145/115790.115835).
- **Nutzen:** Formale und empirische Grundlage dafür, dass Schätzfehler abgeleitete Kosten und Pläne beeinflussen.
- **Grenze:** Schwerpunkt auf Join-Größen; für das Projekt nur als allgemeiner Kardinalitätsbeleg verwenden.

### S09 – Leis et al. (2015)

- **Nachweis:** *Proceedings of the VLDB Endowment* 9(3), 204–215. DOI: [10.14778/2850583.2850594](https://doi.org/10.14778/2850583.2850594); [offener Volltext](https://vldb.org/pvldb/vol9/p204-leis.pdf).
- **Nutzen:** Empirische Analyse realer Optimizer; zeigt die Bedeutung von Kardinalitätsschätzung und physischem Design.
- **Grenze:** Join-Order-Benchmark und relationale Systeme, keine MongoDB-Produktanalyse.

### S28 – Tao et al. (2025)

- **Nachweis:** *Databases Theory and Applications: 35th Australasian Database Conference, ADC 2024*, Lecture Notes in Computer Science 15449, 99–113. Springer Nature Singapore, veröffentlicht 2025. DOI: [10.1007/978-981-96-1242-0_8](https://doi.org/10.1007/978-981-96-1242-0_8). Das Kapitel verweist auf [arXiv:2409.16544](https://doi.org/10.48550/arXiv.2409.16544) als erweiterte Fassung derselben Arbeit.
- **Nutzen:** Peer-reviewte, MongoDB-spezifische Analyse der trial-basierten FPTP-Planwahl. Belegt Kandidatenpläne, Round-Robin-Testphase, produktivitätsbasierte Bewertung, Wiederverwendung über den Plan Cache und empirisch beobachtete Fälle, in denen ein Index Scan gegenüber einem Collection Scan nachteilig ist.
- **Grenze:** Die Experimente verwenden MongoDB 7.0.1 und einfache Abfragen mit zwei Range-Prädikaten. Quantitative Ergebnisse werden daher nicht auf den eigenen Benchmark mit MongoDB 8.2.11 übertragen. Buchkapitel und Preprint sind zwei Fassungen derselben Studie und gelten nicht als voneinander unabhängige Belege.

## Dokumentdatenbanken und NoSQL

### S10 – Cattell (2011)

- **Nachweis:** *ACM SIGMOD Record* 39(4), 12–27, Ausgabe Dezember 2010, DOI-Veröffentlichung 2011. DOI: [10.1145/1978915.1978919](https://doi.org/10.1145/1978915.1978919); [Volltext beim Herausgeber](https://sigmod.org/publications/sigmodRecord/1012/04.surveys.cattell.pdf).
- **Nutzen:** Systematische Einordnung skalierbarer SQL- und NoSQL-Datenspeicher und ihrer Architekturmerkmale.
- **Grenze:** Frühphase der NoSQL-Systeme; nicht für aktuelle MongoDB-Features verwenden.

### S11 – Kleppmann (2017)

- **Nachweis:** *Designing Data-Intensive Applications*, O'Reilly, 1. Auflage. ISBN 978-1-4919-0306-3. [Verlagsseite](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/).
- **Nutzen:** Dokumentmodell, Lastbeschreibung, Skalierbarkeit und allgemeine System-Trade-offs.
- **Grenze:** Sekundärquelle; konkrete MongoDB-Eigenschaften benötigen S22 bis S27.

### S12 – Sadalage und Fowler (2012)

- **Nachweis:** *NoSQL Distilled*, Addison-Wesley, 1. Auflage. ISBN 978-0-321-82662-6. [Verlagsseite](https://www.pearson.com/en-us/subject-catalog/p/nosql-distilled-a-brief-guide-to-the-emerging-world-of-polyglot-persistence/P200000009587/9780133036121).
- **Nutzen:** Knappes Begriffs- und Modellfundament für NoSQL und Dokumentdatenbanken.
- **Grenze:** Praxisorientiertes Fachbuch; nur für Einführung und Abgrenzung, nicht als Beleg interner Indexmechanismen.

## Benchmarking, Statistik und Reproduzierbarkeit

### S13 – Jain (1991)

- **Nachweis:** *The Art of Computer Systems Performance Analysis*, Wiley. ISBN 978-0-471-50336-1. [Autorenseite](https://www.cse.wustl.edu/~jain/books/perfbook.htm).
- **Nutzen:** Klassisches Referenzwerk zu Experimentaldesign, Messung, Vergleich und Statistik.
- **Grenze:** Seitenangaben müssen vor Einbau anhand der verwendeten Ausgabe geprüft werden.

### S14 – Wohlin et al. (2012)

- **Nachweis:** *Experimentation in Software Engineering*, Springer, 1. Auflage. DOI: [10.1007/978-3-642-29044-2](https://doi.org/10.1007/978-3-642-29044-2).
- **Nutzen:** Strukturierter Prozess für Planung, Durchführung, Analyse und Validitätsbewertung kontrollierter Experimente.
- **Grenze:** Software-Engineering-Methodik; auf das Datenbankexperiment begründet übertragen.

### S15 – Cooper et al. (2010)

- **Nachweis:** *Proceedings of the 1st ACM Symposium on Cloud Computing*, 143–154. DOI: [10.1145/1807128.1807152](https://doi.org/10.1145/1807128.1807152).
- **Nutzen:** Primärquelle zu YCSB und zur Gestaltung wiederholbarer Benchmarks für Cloud-/NoSQL-Datensysteme.
- **Grenze:** Das Projekt verwendet nicht YCSB; übernommen werden nur Prinzipien der Workload- und Ergebnisdokumentation.

### S16 – Georges, Buytaert und Eeckhout (2007)

- **Nachweis:** *ACM SIGPLAN Notices* 42(10), 57–76. DOI: [10.1145/1297105.1297033](https://doi.org/10.1145/1297105.1297033); [institutioneller Datensatz](https://biblio.ugent.be/publication/417084).
- **Nutzen:** Nichtdeterminismus, Wiederholungen, Startup-/Steady-State-Unterscheidung und statistisch rigorose Auswertung.
- **Grenze:** Java/JIT-spezifische Teile werden nicht auf Python oder MongoDB übertragen.

### S17 – Mytkowicz et al. (2009)

- **Nachweis:** *Proceedings of ASPLOS 2009*, 265–276. DOI: [10.1145/1508244.1508275](https://doi.org/10.1145/1508244.1508275).
- **Nutzen:** Zeigt, dass scheinbar harmlose Umgebungsfaktoren Messbias verursachen können; begründet kontrollierte Umgebung und vorsichtige Laufzeitinterpretation.
- **Grenze:** Compiler-/Architekturkontext; nur methodische Schlussfolgerungen verwenden.

### S18 – Kalibera und Jones (2013)

- **Nachweis:** *Proceedings of ISMM 2013*, 63–74. DOI der Proceedings-Fassung: [10.1145/2491894.2464160](https://doi.org/10.1145/2491894.2464160); [Autorenrepositorium](https://kar.kent.ac.uk/33611/). Das Repositorium nennt zusätzlich den DOI der in *ACM SIGPLAN Notices* erschienenen Fassung (`10.1145/2464157.2464160`).
- **Nutzen:** Hierarchische Wiederholungen, Unsicherheit, Effektgrößen und effiziente Versuchsplanung.
- **Grenze:** Methoden sind allgemeiner als das kleine Seminarprofil; die Arbeit darf fünf Wiederholungen nicht als umfassende statistische Absicherung überzeichnen.

## Architektur, Validität und Trade-offs

### S19 – Bass, Clements und Kazman (2021)

- **Nachweis:** *Software Architecture in Practice*, 4. Auflage, Addison-Wesley. ISBN 978-0-13-688609-9. [Verlagsseite](https://www.pearson.com/en-us/subject-catalog/p/software-architecture-in-practice/P200000000111/9780136886099).
- **Nutzen:** Architektur als Mittel zur Beherrschung von Qualitätsanforderungen und zur nachvollziehbaren Strukturierung eines Systems.
- **Grenze:** Kein Beleg für konkrete Python-Modulentscheidungen; diese werden zusätzlich am Repository gezeigt.

### S20 – Shasha und Bonnet (2002)

- **Nachweis:** *Database Tuning: Principles, Experiments, and Troubleshooting Techniques*, Morgan Kaufmann. ISBN 978-1-55860-753-8. [Verlagsplattform](https://www.oreilly.com/library/view/database-tuning/9781558607538/).
- **Nutzen:** Index-Tuning, Zugriffpläne, kontrollierte Experimente und Read-/Write-/Storage-Trade-offs.
- **Grenze:** Relationale Beispiele; nur systemübergreifende Tuningprinzipien übertragen.

### S21 – Hoefler und Belli (2015)

- **Nachweis:** *Proceedings of SC15*, 73:1–73:12. DOI: [10.1145/2807591.2807644](https://doi.org/10.1145/2807591.2807644); [Autorenmetadaten](https://htor.inf.ethz.ch/publications/index.php?pub=222).
- **Nutzen:** Regeln für reproduzierbare, interpretierbare Performanceberichte und transparente Darstellung von Streuung.
- **Grenze:** HPC-Kontext; auf lokale Datenbankmessungen nur methodisch übertragen.

## Technische Primärdokumentation

### S22 – MongoDB: Indexes

- **Nachweis:** MongoDB Database Manual v8.0, [Indexes](https://www.mongodb.com/docs/v8.0/indexes/), Abruf 20.07.2026.
- **Nutzen:** Belegt B-Tree-Verwendung, Full-Scan-Verhalten ohne geeigneten Index und Write-Overhead zusätzlicher Indexe.
- **Grenze:** Herstellerquelle; allgemeine Indextheorie wird durch S01 bis S05 abgesichert.

### S23 – MongoDB: ESR Guideline

- **Nachweis:** MongoDB Database Manual v8.0, [The ESR Guideline](https://www.mongodb.com/docs/v8.0/tutorial/equality-sort-range-guideline/), Abruf 20.07.2026.
- **Nutzen:** Produktprimärquelle für Reihenfolge von Equality-, Sort- und Range-Feldern sowie Sort-Vermeidung.
- **Grenze:** Guideline statt universeller Regel; ERS wird bei hochselektiven Range-Prädikaten ausdrücklich als Alternative genannt.

### S24 – MongoDB: Multikey Indexes

- **Nachweis:** MongoDB Database Manual v8.0, [Multikey Indexes](https://www.mongodb.com/docs/v8.0/core/indexes/index-types/index-multikey/), Abruf 20.07.2026.
- **Nutzen:** Automatische Multikey-Klassifikation, Array-Indexierung und technische Einschränkungen.
- **Grenze:** Eine Laufzeitverbesserung für wenig selektive Tags wird nicht garantiert.

### S25 – MongoDB: Partial Indexes

- **Nachweis:** MongoDB Database Manual v8.0, [Partial Indexes](https://www.mongodb.com/docs/v8.0/core/index-partial/), Abruf 20.07.2026.
- **Nutzen:** Belegt `partialFilterExpression`, kleinere Indexmenge und Query-Bedingung für vollständige Resultate.
- **Grenze:** Die konkrete Speicherersparnis des Projekts ist eine eigene Messung des finalen Referenzlaufs und wird nicht aus der Dokumentation abgeleitet; die einmalige Erstellungsdauer erlaubt keine allgemeine Write-Performance-Aussage.

### S26 – MongoDB: Explain Results

- **Nachweis:** MongoDB Database Manual v8.0, [Explain Results](https://www.mongodb.com/docs/v8.0/reference/explain-results/), Abruf 20.07.2026.
- **Nutzen:** Definitionen von `executionTimeMillis`, `totalDocsExamined`, `totalKeysExamined`, `nReturned`, `COLLSCAN`, `IXSCAN` und Planbaum.
- **Grenze:** MongoDB weist selbst darauf hin, dass Explain-Laufzeit nicht zwingend repräsentativ für steady-state Query-Laufzeit ist und dass die Ausgabe strukturabhängig variieren kann.

### S27 – PyMongo: `Database.command`

- **Nachweis:** PyMongo 4.8.0 API, [`pymongo.database.Database.command`](https://pymongo.readthedocs.io/en/4.8.0/api/pymongo/database.html#pymongo.database.Database.command), Abruf 20.07.2026.
- **Nutzen:** Belegt die im Projekt verwendete Schnittstelle zum Senden des `explain`-Commands und zum Empfangen des Ergebnisdokuments.
- **Grenze:** API-Beleg, keine wissenschaftliche Theoriequelle.
