# 3.2 Versuchsdesign und Systemumgebung

Der Benchmark folgt einem kontrollierten Versuchsdesign, bei dem der Datenbestand für jede Skalierungsstufe deterministisch neu erzeugt und jede Indexstrategie unter demselben Profil ausgeführt wird. Kontrollierte Bedingungen, Wiederholungen und eine dokumentierte Konfiguration verbessern die Nachvollziehbarkeit eines Performanceexperiments, beseitigen umgebungsbedingte Einflüsse jedoch nicht vollständig. <!-- UNCHECKED: Raj Jain, The Art of Computer Systems Performance Analysis: Techniques for Experimental Design, Measurement, Simulation, and Modeling, 1991 ; Claes Wohlin et al., Experimentation in Software Engineering, 2012 ; Torsten Hoefler und Roberto Belli, Scientific Benchmarking of Parallel Computing Systems: Twelve Ways to Tell the Masses When Reporting Performance Results, 2015 -->

Die folgende Umgebung stammt aus dem Manifest des finalen Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`:

| Merkmal | Ausprägung |
| --- | --- |
| MongoDB | 8.2.11 |
| Python | 3.14.5 |
| Betriebssystem | Windows 11 |
| Ausführung | lokale Docker-Umgebung |
| Zufallsseed | 42 |
| deklarierte Docker-Limits | 2 CPUs, 2.048 MB RAM |
| zentrale Pakete | PyMongo 4.17.0, pandas 3.0.3, Matplotlib 3.11.0, Plotly 6.9.0 |

*Tabelle: Systemumgebung. Eigene Darstellung auf Grundlage des Manifests des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*

Das Manifest verzeichnet außerdem den Git-Commit `cf16ca3e6a83b0a0bfd8edec84fddb56eeb868e1` und einen veränderten Arbeitsbaum. Der Commit identifiziert daher nicht allein den vollständigen Quellstand des Laufs. Manifest, Rohdaten und erzeugte Berichte dokumentieren die konkrete Ausführung, garantieren aber wegen Hardware-, Betriebssystem- und Hosteinflüssen keine identischen Laufzeiten auf anderen Systemen.

Der Vergleich bleibt bewusst innerhalb derselben MongoDB-Instanz. Dadurch werden keine Unterschiede zwischen Datenbanksystemen vermischt; zugleich erlaubt das Design keine Aussagen über relationale Alternativen, Clusterkonfigurationen oder verteilte Ausführung.
