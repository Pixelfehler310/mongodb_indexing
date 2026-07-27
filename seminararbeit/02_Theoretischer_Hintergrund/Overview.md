# 02 Theoretischer Hintergrund

## Ausgearbeitete Abschnitte

- [2.1 Dokumentenorientierte Datenbanken und die Rolle der Indexierung](01_Dokumentdatenbanken_und_Indexierung.md)
- [2.2 B-Tree-artige Indexstrukturen](02_B_Tree_Indexstrukturen.md)
- [2.3 Selektivität, Query Shape und Zugriffspfade](03_Selektivitaet_und_Zugriffspfade.md)
- [2.4 Compound Indexes und die ESR-Guideline](04_Compound_Indexes_und_ESR.md)
- [2.5 Multikey- und Partial-Indexes](05_Multikey_und_Partial_Indexes.md)
- [2.6 Explain-Pläne und strukturelle Metriken](06_Explain_Metriken.md)

## Quellenkommentar-Konvention

- Quellen erscheinen im Arbeitsentwurf nicht als sichtbare `(vgl. ...)`-Verweise im Fließtext.
- Jeder externe, belegpflichtige Satz erhält unmittelbar nach seinem Satzzeichen einen einzeiligen HTML-Kommentar der Form `<!-- UNCHECKED: Autor, Titel, Jahr ; Autor, Titel, Jahr -->`.
- Mehrere Quellen werden durch ` ; ` getrennt; Quellen-IDs und Fundstellen bleiben in der Belegmatrix statt im Fließtextkommentar.
- Die bereits ausgearbeiteten Theorieabschnitte verwenden teilweise noch die ältere mehrzeilige Kommentardarstellung. Sie werden beim geplanten Kürzungs- und Quellenprüfungsdurchgang an die einzeilige Satzend-Konvention angepasst.
- Alle Fundstellen bleiben bis zur Prüfung am Original vorläufig. Bei Büchern ist zusätzlich die Pagination der tatsächlich verwendeten Ausgabe zu kontrollieren.
- Direkte Zitate werden weiterhin nur nach Prüfung von Wortlaut und exakter Fundstelle aufgenommen.

## Zweck des Kapitels

- Begriffe und Konzepte erklären, die für die Interpretation der Messungen notwendig sind.

## Zentrale Argumente

- B-Tree-artige Indexe reduzieren Suchaufwand, aber nur bei geeigneter Selektivität und Abfrageform.
- Compound-Indexe hängen stark von Feldreihenfolge ab; die ESR-Regel erklärt Szenario B.
- Multikey- und Partial-Indexe optimieren spezielle Datenformen bzw. Teilmengen.

## Detaillierte Stichpunkte

- MongoDB Collection und Dokumentmodell: `products` mit `productId`, `category`, `price`, `tags`, `isActive`, `specifications`, `createdAt`.
- Collection Scan vs. Index Scan: Unterschied zwischen `totalDocsExamined` und `totalKeysExamined`.
- B-Tree/B+-Tree-Prinzip: geordnete Zugriffsstruktur, logarithmische Suche als theoretisches Grundmodell.
- Selektivität: Hoher Nutzen bei stark einschränkenden Prädikaten; schwacher Nutzen bei sehr breiten Treffermengen wie `tags: "outdoor"`.
- ESR-Regel: Equality-Felder vor Sort-Feld; im Projekt umgesetzt als `{category: 1, isActive: 1, price: -1}`.
- Multikey: Array-Felder erzeugen mehrere Indexeinträge; korrekt für `tags`, aber abhängig von Häufigkeit des Tags.
- Partial Index: Index enthält nur Dokumente mit `isActive: true`; Query muss diesen Filter enthalten.
- Explain-Metriken: Laufzeit als noisy Signal, strukturelle Metriken als stärkerer Nachweis.

## Projekt- und Results-Bezug

- `indexes/registry.py` enthält alle theoretischen Indexformen als konkrete Strategien.
- Szenario C zeigt, warum „Index wird genutzt“ nicht gleich „schneller“ bedeutet.

## Mögliche Abbildungen und Tabellen

- Tabelle: Indexstrategie, MongoDB-Definition, erwarteter Effekt.
- Codeausschnitt: `compound_esr` und `partial_product_active`.

## Quellen, zu prüfen

- Bayer/McCreight, „Organization and Maintenance of Large Ordered Indexes“, 1972.
- Comer, „The Ubiquitous B-Tree“, ACM Computing Surveys, 1979.
- Graefe, „Modern B-Tree Techniques“, 2011.
- MongoDB Manual: Compound Indexes, Multikey Indexes, Partial Indexes, Explain Results.

## Belegpflicht / TODO

- TODO: ESR-Regel aus offizieller MongoDB-Dokumentation belegen.
- TODO: MongoDB-interne Indexstruktur präzise formulieren, ohne unbelegte Implementierungsdetails zu behaupten.
