# 3.4 Messmethodik und Auswertungsregeln

Für jede Skalierung wird die Benchmark-Datenbank zurückgesetzt, der Datensatz erzeugt und anschließend jedes vorgesehene Szenario-Strategie-Paar isoliert ausgeführt. Vor dem Strategiewechsel werden benutzerdefinierte Indexe entfernt; danach wird der benötigte Index aufgebaut und der Plan-Cache entsprechend dem Seminarprofil behandelt. Auf zwei Warmups folgen fünf gespeicherte Messwiederholungen. Die Pipeline prüft außerdem, ob die verglichenen Strategien dieselben Resultate liefern, und persistiert die vollständigen Explain-Pläne. Aus drei Skalen, zwölf Paaren und fünf Wiederholungen entstehen 180 Messzeilen; die Warmups sind darin nicht enthalten.

Die Auswertung verwendet `totalDocsExamined`, `totalKeysExamined`, `nReturned`, die vorhandenen Planstufen, den verwendeten Index und eine mögliche Sort-Stage. MongoDB definiert diese Ausführungsstatistiken im Ergebnis von `explain("executionStats")`. <!-- UNCHECKED: MongoDB Inc., Explain Results, 2026 -->

Laufzeiten werden als Median berichtet und zusammen mit Quartilen beziehungsweise Interquartilsabstand sowie den Strukturmetriken interpretiert. Einzelne Zeitmessungen reichen wegen möglicher Laufzeit- und Umgebungsschwankungen nicht als alleiniger Performancebeleg aus. <!-- UNCHECKED: Raj Jain, The Art of Computer Systems Performance Analysis: Techniques for Experimental Design, Measurement, Simulation, and Modeling, 1991 ; Andy Georges, Dries Buytaert und Lieven Eeckhout, Statistically Rigorous Java Performance Evaluation, 2007 ; Tomas Kalibera und Richard E. Jones, Rigorous Benchmarking in Reasonable Time, 2013 -->

Das Verhältnis `totalDocsExamined/nReturned` dient ausschließlich als projektinterne Interpretationshilfe. Indexgröße und einmalige Erstellungsdauer ergänzen die Query-Metriken; eine Write- oder Update-Workload wurde nicht gemessen.

Die Hypothesenbewertung priorisiert deshalb reproduzierbare Plan- und Mengenänderungen. Ein Laufzeitvorteil wird nur gemeinsam mit diesen Beobachtungen eingeordnet; ein verwendeter Index gilt nicht allein wegen einer `IXSCAN`-Stufe als effizient.
