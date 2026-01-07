# KI-Einsatz

Der Code ist im Oktober und November 2025 mit Unterstützung von Claude
Sonnet 4.5 (Anthropic) entstanden. Eingesetzt habe ich das Modell für Code
nach meiner Spezifikation, für Unit Tests, Docstrings und README sowie für
Refactoring und Fehlersuche.

| Anteil | Wo |
|---|---|
| Weitgehend generiert | Step-Logik in `core_env.py`, Tests in `test_env_basic.py`, Docstrings |
| Von mir spezifiziert, generiert umgesetzt | Dispatcher (`greedy.py`, `mip_dispatcher.py`), Szenario-Generierung (`scenario.py`), `evaluation/` |
| Von mir | Experimentdesign (Szenarien, Kennzahlen), Schnittstelle des Simulators, Auswertung und Interpretation in der Thesis |

Die generierten Teile habe ich auf logische Korrektheit geprüft und über die
Unit Tests und Benchmark-Läufe validiert. Dateien mit generiertem Code tragen
im Kopf einen Hinweis mit dem verwendeten Prompt.
