# Engstellen-Disposition im Schienenverkehr

Simulationsumgebung meiner Bachelorarbeit „Kapazitätsmanagement im regionalen
Schienenverkehr: Ein modellbasierter Optimierungsansatz“ (Rheinische Hochschule
Köln, Wintersemester 2025/26).

## Worum es geht

Sind Züge verspätet oder konkurrieren sie um dieselbe Strecke, muss eine
Leitstelle in Echtzeit entscheiden, wer zuerst fährt (Train Rescheduling
Problem). Die Arbeit bildet das an einer einzelnen Engstelle ab: Züge kommen
mit Ankunfts- und Sollzeit an, die Engstelle fasst einen Zug, und in jedem
Zeitschritt entscheidet ein Disponent, welcher Zug als Nächstes einfährt.

| Strategie | Klasse | Umsetzung |
|---|---|---|
| FCFS | Heuristik | First Come First Served |
| EDD | Heuristik | Earliest Due Date |
| MIP | Optimierung | OR-Tools CP-SAT, rollierender Horizont (k = 10) |
| RL | Lernend | PPO (Stable-Baselines3), bis 100.000 Schritte, vier Trainingsvarianten |

Verglichen wird auf zwölf Szenarien (A bis L) mit unterschiedlichen Ankunfts-
und Fristenverteilungen, gemessen an mittlerer, p95- und maximaler Verspätung,
an der Auslastung der Engstelle und daran, ob alle Züge abgearbeitet werden.

## Ergebnis

- EDD und MIP liegen nahezu gleichauf und senken die Verspätung gegenüber FCFS
  deutlich. An einem einzelnen Engpass ist das erwartbar: EDD ist dort für die
  maximale Verspätung optimal.
- RL lastet die Engstelle stärker aus und hält in einfachen und mittleren
  Szenarien die mittlere Verspätung auf dem Niveau von EDD und MIP. Dafür
  streuen die Ergebnisse stärker, mit einzelnen starken Ausreißern und
  teilweise unvollständigen Episoden.
- Die Unterschiede zwischen den RL-Varianten sind größer als die zwischen den
  Verfahrensklassen. Das Trainingsregime entscheidet mehr als die Wahl RL
  oder MIP.

RL ist in diesem Modell damit eher Ergänzung als Ersatz konventioneller
Disposition, etwa als Vorschlagsgeber neben einem deterministischen Kern.

## Ausführen

```bash
pip install -r requirements.txt
python engstellensim/scripts/run_greedy.py A          # FCFS und EDD auf Szenario A
python engstellensim/scripts/run_mip.py B             # zusätzlich MIP
python engstellensim/scripts/evaluate_all_benchmarks.py   # alle zwölf Szenarien
pytest -q
```

Die Ergebnisse der Arbeit liegen als CSV in `engstellensim/results/`.

## Aufbau

```
engstellensim/
  env/          Simulator, Szenarien, Gymnasium-Wrapper
  dispatchers/  FCFS, EDD, MIP, RL
  config/       Szenarien A bis L als YAML
  evaluation/   Kennzahlen und Szenario-Berichte
  scripts/      Experimente
  models/       trainierte PPO-Agenten
  tests/
```

## KI-Einsatz

Teile des Codes sind mit Claude Sonnet 4.5 entstanden. Welche, mit welchem
Prompt und wie geprüft, steht in den Dateiköpfen und in
[docs/AI_DOCUMENTATION.md](docs/AI_DOCUMENTATION.md). Experimentdesign,
Architektur und Auswertung stammen von mir.
