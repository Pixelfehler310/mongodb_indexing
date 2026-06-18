Anforderungsdokument (Spezifikation) – Seminararbeit MongoDB Indexing
1. Projekttitel & Zielsetzung
Arbeitstitel: Empirische Untersuchung von Indizierungsstrategien zur Performance-Optimierung in dokumentenorientierten Datenbanken am Beispiel eines E-Commerce-Produktkatalogs.

Ziel: Das Ziel der Arbeit ist es, die Auswirkungen verschiedener MongoDB-Index-Typen auf die Abfrage-Latenz (Query Performance) bei steigenden Datenmengen empirisch zu messen und zu bewerten.

Fokus: Reiner In-Database-Vergleich innerhalb einer MongoDB-Instanz (kein Vergleich zu relationalen Systemen), basierend auf der ESR-Regel (Equality, Sort, Range).

2. System-Setup & Infrastruktur
Die Testumgebung wird vollständig containerisiert, um reproduzierbare Messergebnisse zu garantieren.

Datenbank: MongoDB (aktuelle Community Edition) als einzelner Docker-Container.

Ressourcen-Limitierung: (Optional, aber empfohlen für stabilere Benchmarks) Der Container erhält feste CPU- und RAM-Limits (z. B. --memory="2g"), damit Hintergrundprozesse des Host-Systems die Messergebnisse nicht verfälschen.

Benchmark-Client: Ein eigenständiges Python-Skript (unter Verwendung von pymongo), das außerhalb oder innerhalb des Docker-Netzwerks die Testdaten generiert und die Queries sequenziell abfeuert.

3. Datenmodell (E-Commerce Produktkatalog)
Um die Index-Typen praxisnah zu testen, wird eine Collection products mit folgendem, synthetisch generiertem BSON-Schema definiert:

JSON
{
  "_id": "ObjectId",
  "productId": "string (UUIDv4)",
  "title": "string",
  "category": "string (z.B. 'Sports', 'Electronics', 'Fashion')",
  "price": "double (Bereich 5.00 bis 999.00)",
  "tags": ["string", "string", "... (1-5 Einträge pro Dokument)"],
  "isActive": "boolean (wahr/falsch, Verhältnis ca. 80/20)",
  "specifications": {
    "brand": "string",
    "weight": "double"
  },
  "createdAt": "date"
}
Datenvolumen für die Testreihen:
Die Messungen werden in drei Skalierungsstufen durchgeführt, um das Verhalten bei Datenwachstum aufzuzeigen:

Stufe S: 10.000 Dokumente (Small)

Stufe M: 100.000 Dokumente (Medium)

Stufe L: 500.000 Dokumente (Large)

4. Zu untersuchende Index-Strategien
Die Arbeit evaluiert genau vier Index-Konfigurationen auf der Collection:

Baseline (Kein Index): Abfragen laufen direkt gegen die rohe Collection (COLLSCAN).

Single Field Index: Index auf das Feld category.

Compound Index (nach ESR): Zusammengesetzter Index auf {"category": 1, "price": 1, "isActive": 1} zur Optimierung komplexer Filter- und Sortierketten.

Multikey Index: Index auf das Array-Feld tags.

Partial Index: Index auf productId, der jedoch nur Dokumente mit {"isActive": true} berücksichtigt, um Speicherplatz einzusparen.

5. Test-Szenarien & Query-Patterns
Jede Index-Strategie wird mit einer spezifischen, realistischen Abfrage konfrontiert.

Szenario A: Die Standard-Filterung (Single Field vs. Baseline)
Query: Finde alle Produkte der Kategorie "Sports".

Erwartung: Wechsel von COLLSCAN zu IXSCAN, drastische Reduzierung der Suchzeit bei Stufe M und L.

Szenario B: Der Shop-Filter mit Sortierung (Die ESR-Validierung)
Query: Suche alle Produkte aus Kategorie "Electronics", die isActive: true sind, sortiert nach price (absteigend).

Testlauf 1: Ohne Index.

Testlauf 2: Mit einem "schlechten" Compound Index (falsche Reihenfolge, z. B. Sortierung vor Equality).

Testlauf 3: Mit dem optimalen Compound Index nach der ESR-Regel.

Szenario C: Die Tag-Suche (Multikey-Validierung)
Query: Finde alle Produkte, die den Tag "outdoor" besitzen.

Fokus: Analyse, wie MongoDB die Index-Invertierung für Arrays handhabt.

6. Zu erfassende Metriken (Messergebnisse)
Die Daten für den praktischen Teil der Arbeit werden über den MongoDB-Befehl .explain("executionStats") extrahiert. Folgende Kennzahlen müssen für jede Query und jede Datenstufe dokumentiert werden:

Execution Time (executionTimeMillis): Die reine Abfragedauer in Millisekunden.

Documents Examined (totalDocsExamined): Wie viele Dokumente musste MongoDB real anfassen? (Ziel bei perfektem Index: Identisch mit den zurückgegebenen Dokumenten).

Keys Examined (totalKeysExamined): Wie viele Index-Einträge wurden durchsucht?

In-Memory Sort (hasSortStage): Musste MongoDB die Daten im RAM sortieren (true) oder konnte die Sortierung direkt aus dem Index gelesen werden (false)?

7. Zeitplan & Meilensteine (2-Wochen-Sprint)
[Woche 1: Setup & Messung] ──> [Woche 2: Schreiben & Abgabe]
  - Tag 1-2: Docker & Python-Skript      - Tag 8-10: Methodik & Auswertung
  - Tag 3-4: Daten generieren & Tests    - Tag 11-12: Grundlagen & Diskussion
  - Tag 5-7: Rohdaten in Grafiken        - Tag 13-14: Review & Formatierung
Tag 1 – 2: Aufsetzen des Docker-Containers; Schreiben des Python-Skripts zur Datengenerierung (z.B. mit Schleifen und Zufallswerten).

Tag 3 – 4: Durchführung der Benchmarks über alle drei Datenstufen (S, M, L) hinweg; Sichern der explain()-Outputs als JSON-Dateien.

Tag 5 – 7: Auswertung der JSON-Daten; Erstellung von Diagrammen (z. B. Liniendiagramme: Datenmenge vs. Zeit). Ende Woche 1: Der praktische Teil steht empirisch.

Tag 8 – 10: Schreiben der Kapitel Methodik und Praktischer Teil (Interpretation der Grafiken).

Tag 11 – 12: Schreiben der Kapitel Grundlagen (B-Tree, Index-Typen, ESR-Regel) und Diskussion (Read- vs. Write-Performance-Tradeoff).

Tag 13 – 14: Einleitung, Fazit, Quellenprüfung (MongoDB Docs, Scholar) und finaler Text-Review für die 4000 Worte.

Mit diesem Dokument hast du eine glasklare Struktur. Wenn du möchtest, können wir als Nächsten Schritt das Python-Skript für die Datengenerierung aufsetzen, damit du direkt an Tag 1 die Datenbasis hast.