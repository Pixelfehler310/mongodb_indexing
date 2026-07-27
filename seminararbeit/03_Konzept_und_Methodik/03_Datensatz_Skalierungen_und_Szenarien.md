# 3.3 Datensatz, Skalierungen und Szenarien

Als Datenbasis dient ein synthetischer E-Commerce-Produktkatalog. Jedes Dokument enthält unter anderem die skalaren Felder `productId`, `category`, `price` und `isActive`, das Array `tags` sowie das eingebettete Dokument `specifications`. Der Aktivstatus ist ungefähr im Verhältnis 80 zu 20 verteilt. Durch den festen Seed 42 entstehen für wiederholte Läufe dieselben Produktdaten und Verteilungen. Für den aktiven Produkt-Lookup wird je Skalierung einmal eine aktive `productId` bestimmt und anschließend unverändert für alle verglichenen Strategien verwendet.

Kategorien und Tags folgen gewichteten Verteilungen, damit sowohl breite als auch stärker eingrenzende Prädikate auftreten. Bei 500.000 Dokumenten umfasst die Kategorie `Sports` 90.288 Produkte; für das Compound-Szenario erfüllen 71.564 Dokumente die Kombination aus `Electronics` und aktivem Status. Diese Verteilungen sind Teil des erzeugten Datensatzes und keine nachträgliche Auswahl anhand der gemessenen Laufzeiten.

Der Seminar-Benchmark umfasst 10.000, 100.000 und 500.000 Dokumente. Die Szenarien bilden gezielt die vier untersuchten Indexentscheidungen ab:

| Hypothese | Query Shape | Verglichene Strategien | Bewertungskriterium |
| --- | --- | --- | --- |
| H1 | `category: "Sports"` | Baseline, Single Field | weniger untersuchte Dokumente |
| H2 | Kategorie und Aktivstatus, absteigend nach Preis | Baseline, Sort-first-Index, ESR-Index | weniger Keys und Dokumente, keine Sort-Stage |
| H3 | `tags: "outdoor"` beziehungsweise `"limited"` | Baseline, Multikey | Nutzen in Abhängigkeit von der Selektivität |
| H4 | aktive `productId` und `isActive: true` | Baseline, Full Index, Partial Index | präziser Lookup und geringere Indexgröße |

*Tabelle: Szenario-Hypothesen-Matrix. Eigene Darstellung auf Grundlage des implementierten Seminarprofils.*

`outdoor` und `limited` sind zwei Varianten desselben Multikey-Experiments. Sie unterscheiden sich gezielt in ihrer Häufigkeit, damit die Indexnutzung von ihrem praktischen Laufzeitnutzen getrennt werden kann. Die Szenarien sind kontrollierte Ausschnitte typischer Katalogabfragen und keine repräsentative Gesamtworkload eines produktiven Onlineshops.

Die Baseline entfernt alle benutzerdefinierten Indexe; der von MongoDB automatisch verwaltete `_id`-Index bleibt bestehen. <!-- UNCHECKED: MongoDB Inc., Indexes, 2026 -->

Für die untersuchten Query Shapes ist er jedoch nicht der vorgesehene Zugriffspfad. Jede weitere Strategie erzeugt ausschließlich den für ihren Vergleich benötigten Index.
