# Dokumentation

## Überblick

Dieser Ordner enthält die Dokumentation des DispatchEnv-Projekts für die Bachelor-Thesis.

## Dateien

### `AI_DOCUMENTATION.md`
**Dokumentation der AI-Unterstützung**

Beschreibt transparent:
- Welche KI-Tools verwendet wurden (Claude Sonnet 4.5)
- Wofür AI eingesetzt wurde (Code-Generierung, Dokumentation, Testing)
- Wie die Qualitätssicherung erfolgte (manuelle Review, Tests, Validierung)
- Ethische Transparenz und akademische Standards

## Reproduzierbarkeit

Alle Ergebnisse sind reproduzierbar mit:

```bash
# Vollständige Benchmark-Suite
python -m engstellensim.scripts.evaluate_all_benchmarks

# Results in: engstellensim/results/benchmark_comparison.csv
```

## Hinweise

- Alle Seeds dokumentiert (42, 123, 456, 789, 999)
- Alle KPIs mit Berechnungsformeln definiert
- Alle Szenarien mit YAML-Konfigurationen hinterlegt
- Vollständig deterministisch und nachvollziehbar

## Kontakt

Bei Fragen zur Dokumentation oder Reproduktion:  
GitHub Issues: https://github.com/cmuenzin/dispatchEnv/issues
