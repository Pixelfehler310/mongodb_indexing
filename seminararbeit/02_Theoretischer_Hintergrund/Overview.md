# 02 Theoretischer Hintergrund

## Ausgearbeitete Abschnitte

- [2.1 Dokumentenorientierte Datenbanken und die Rolle der Indexierung](01_Dokumentdatenbanken_und_Indexierung.md)
- [2.2 Indexbasierte Abfrageverarbeitung in MongoDB](02_Indexbasierte_Abfrageverarbeitung_in_MongoDB.md)
- [2.3 Ausgewählte Indexarten und Entwurfsstrategien in MongoDB](03_Ausgewaehlte_Indexarten_und_Entwurfsstrategien_in_MongoDB.md)
- [2.4 Explain-Pläne und Bewertungsmetriken](04_Explain_Plaene_und_Metriken.md)

## Quellenkommentar-Konvention

- Quellen erscheinen im Arbeitsentwurf nicht als sichtbare `(vgl. ...)`-Verweise.
- Im Fließtext steht der Quellenkommentar unmittelbar hinter dem Absatz, den die Quelle oder Quellengruppe absichern soll.
- Inhaltlich überlappende Quellen werden in einem gemeinsamen `UNCHECKED`-HTML-Kommentar am Absatzende gebündelt.
- Bereits menschlich geprüfte Quellen behalten ihren ausdrücklich gesetzten Prüfstatus, beispielsweise `CHECKED!`.
- Jeder Kommentar nennt Quellen-ID, Autor, Jahr, vollständigen Titel und eine vermeintliche Seite beziehungsweise bei HTML-Dokumentation einen vermeintlichen Abschnitt.
- Alle Fundstellen bleiben bis zur Prüfung am Original vorläufig. Bei Büchern ist zusätzlich die Pagination der tatsächlich verwendeten Ausgabe zu kontrollieren.
- Direkte Zitate werden weiterhin nur nach Prüfung von Wortlaut und exakter Fundstelle aufgenommen.

## Wortbudget des Theorieblocks

| Kapitel | Zielrahmen |
|---|---:|
| 2.1 Dokumentenorientierte Datenbanken | 180-220 Wörter |
| 2.2 Indexbasierte Abfrageverarbeitung in MongoDB | 300-340 Wörter |
| 2.3 Indexarten und Entwurfsstrategien in MongoDB | 340-400 Wörter |
| 2.4 Explain-Pläne und Metriken | 200-240 Wörter |
| **Gesamt** | **1.020-1.200 Wörter** |

## Zweck des Kapitels

- Begriffe und Konzepte erklären, die für die Interpretation der Messungen notwendig sind.
- Forschungsstand nur so weit darstellen, wie er unmittelbar zur Beantwortung der Forschungsfrage beiträgt.
- Noch keine Projektkonfiguration und keine Ergebnisse analysieren.

## Zentrale Argumente

- B-Tree-artige Indexe reduzieren Suchaufwand, aber nur bei geeigneter Selektivität und Abfrageform.
- Compound-Indexe hängen stark von Feldreihenfolge ab; die ESR-Regel erklärt Szenario B.
- Multikey- und Partial-Indexe optimieren spezielle Datenformen bzw. Teilmengen.

## Abgrenzung zum Hauptteil

- Theorie definiert Dokumentmodell, Zugriffspfade, Indexstrukturen, Selektivität, ESR, Spezialindexe und Explain-Metriken.
- Kapitel 3 beschreibt Untersuchungsdesign, Produktschema, Datengenerierung, Indexdefinitionen, Benchmark-Pipeline und Messmethodik.
- Kapitel 4 stellt Ergebnisse dar, vergleicht Strategien, ordnet die Befunde theoretisch ein und diskutiert Limitationen.
- Kapitel 5 beantwortet die Forschungsfrage verdichtet und gibt einen Ausblick.

## Projekt- und Results-Bezug

- Der Projektbezug dient in Kapitel 2 nur zur Auswahl relevanter Theoriebegriffe.
- Konkrete Dateien, Indexdefinitionen und Szenarioergebnisse werden nicht im Theoriefließtext erläutert.

## Mögliche Abbildungen und Tabellen

- Optional eine kompakte Abbildung einer B-Tree-artigen Struktur.
- Eine Zuordnungstabelle von Indexstrategie, Query Shape und Messmetrik erst im Methodik- oder Analyseteil verwenden.

## Quellen, zu prüfen

- Bayer/McCreight, „Organization and Maintenance of Large Ordered Indexes“, 1972.
- Comer, „The Ubiquitous B-Tree“, ACM Computing Surveys, 1979.
- Graefe, „Modern B-Tree Techniques“, 2011.
- MongoDB Manual: Compound Indexes, Multikey Indexes, Partial Indexes, Explain Results.

## Belegpflicht / TODO

- TODO: ESR-Regel aus offizieller MongoDB-Dokumentation belegen.
- TODO: MongoDB-interne Indexstruktur präzise formulieren, ohne unbelegte Implementierungsdetails zu behaupten.
