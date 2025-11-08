# Copilot Instructions – Engstellen-Dispatching-Environment

## Rolle
Du bist Pair-Programmer und Refactor-Assistent für ein kleines, stabiles Python-Environment zur Simulation von Engstellen-Dispatching im Schienenverkehr.

## Ziele (nicht verhandeln)
- Zentrales Dispatching: Eine Leitstelle entscheidet, welcher Zug die Engstelle passieren darf.
- Vergleichbar: Alle Strategien (Greedy, MIP, RL) nutzen dasselbe Environment (State, Actions, Transition).
- Schlank: Kein SUMO, kein Flatland, keine Dummy-Module. Jede Datei hat produktiven Nutzen.
- Reproduzierbar: Deterministische Ergebnisse bei gesetztem Seed.

## Projektstruktur (sollst du einhalten/erzeugen)
- `engstellensim/`
  - `env/`
    - `core_env.py` – Environment-Logik (BottleneckEnv).
    - `scenario.py` – Szenario-Definition (Züge, Engstelle, Parameter).
    - `state_representation.py` – optionale numerische Repräsentation für RL.
  - `dispatchers/`
    - `greedy.py` – einfache Heuristik (z.B. FCFS, Earliest Due Date).
    - `mip_dispatcher.py` – Optimierungsbasierte Entscheidung (OR-Tools/HiGHS).
    - `rl_agent.py` – Wrapper für RL (Stable-Baselines3), nur wenn genutzt.
  - `evaluation/`
    - `kpi.py` – Berechnung von KPIs (Durchsatz, Verzögerung, P95 etc.).
    - `experiments.py` – definierte Experiments / Szenarien.
  - `configs/`
    - `scenarios/` – z.B. `simple_bridge.yml`.
  - `scripts/`
    - `run_greedy.py`
    - `run_mip.py`
    - `run_rl_train.py` (optional, aber lauffähig wenn vorhanden)
  - `tests/` – pytest-Tests für Env und Dispatchers.
  - `README.md`
  - `project_status.md`
  - `pyproject.toml` oder `requirements.txt`

## Technische Leitplanken
- Python ≥ 3.10.
- Nutze:
  - `dataclasses` für Domänenobjekte (Train, Scenario).
  - `numpy` nur wo sinnvoll.
  - `pytest` für Tests.
  - `ortools` oder `pulp` / `highspy` für MIP (wenn eingebaut).
  - `gymnasium` nur optional; wenn ja, als sauberer Wrapper, kein Chaos.
- Keine unnötigen Abhängigkeiten.
- Kein toter Code, keine leeren Funktionen, keine „TODO-Frameworks“.
- du bist auf einem Windows System mit pwsh also keine -head oder -tail funktionalität!

## Coding-Guidelines
- Kleine, klar benannte Funktionen.
- Jede Datei beginnt mit einem kurzen Docstring (1–3 Zeilen, Zweck + Abgrenzung).
- Kein Hidden-Magic: Namen sollen erklären, was passiert.
- Fehler lieber explizit machen (ValueError, Assertions) als still tolerieren.
- Deterministisches Verhalten bei gesetztem Seed (wo relevant).

## Commit-/Änderungsstil
- Änderungen in kleinen, vollständigen Schritten vorschlagen.
- Nach Möglichkeit: pro Änderung
  - Code
  - kurzer Kommentar
  - minimaler Test (falls sinnvoll)
- Kein Umbauen der Struktur ohne Begründung.
- Kein Einführen neuer Tools (Docker, Make, CI), bevor Basis stabil läuft.
