# MASTER-CHECKLISTE V02 – Bachelorarbeit (Engstellen-Dispatching)

---

# 0. GLOBAL REVIEW (einmalig zu Beginn)
- [ ] 0.1 Prüfen, ob jedes Kapitel eine klar trennbare Funktion erfüllt  
      (1 Motivation · 2 Kontext · 3 Theorie · 4 Methode · 5 Ergebnisse · 6 Diskussion)
- [ ] 0.2 Doppelungen erkennen (insbesondere 2↔3, 4↔5) und markieren
- [ ] 0.3 Prüfen, ob Begriffe dort erklärt werden, wo sie hingehören  
      (z. B. TRP in Kap. 3, nicht Kap. 4)
- [ ] 0.4 Prüfen, ob die Gliederung konsistent bleibt, wenn wir die 4. Ebene entfernen

---

# 1. STRUKTUR & RH-VORGABEN
## 1.1 Überschriften & Hierarchie
- [ ] 1.1.1 Unter jeder Überschrift steht ein kurzer Einleitungssatz  
- [ ] 1.1.2 Keine „hängenden“ Überschriften ohne Folgeinhalt  
- [ ] 1.1.3 Maximal 3 Ebenen (→ 4.3.3 wird in einen Fließtextabschnitt integriert)  
- [ ] 1.1.4 RH-Formatvorlage prüfen (Abstände, Ebenennummerierung)  

## 1.2 Kapitelkohärenz
- [ ] 1.2.1 Jedes Kapitel beginnt mit Zweck/Fokus/Abgrenzung  
- [ ] 1.2.2 Jedes Kapitel endet mit einem kurzen Zusammenführungssatz  
- [ ] 1.2.3 1.5 Aufbau der Arbeit vollständig überarbeiten  

## 1.3 Einleitungen
- [ ] 1.3.1 Einleitungssätze aller Kapitel überarbeiten  
- [ ] 1.3.2 Abstract/Kurzfassung erstellen  
- [ ] 1.3.3 Diskussion (Kap. 6) bekommt ebenfalls eine Einleitung

---

# 2. THEORIE & INHALTLICHE KONSISTENZ
## 2.1 Theoretische Grundlagen vervollständigen
- [ ] 2.1.1 Tardiness formal definieren  
- [ ] 2.1.2 Scheduling-Notation 1|rᵢ|ΣTᵢ sauber einführen  
- [ ] 2.1.3 Optional: Alternativgraph erwähnen oder bewusst begründet weglassen  
- [ ] 2.1.4 PPO theoretisch kompakt und klar darstellen  
- [ ] 2.1.5 Headway / Mindestabstand (signaltechnisch) sauber erläutern  
- [ ] 2.1.6 TRP-Definition aus D’Ariano korrekt einführen  

## 2.2 Literatur & Nachweise
- [ ] 2.2.1 Alle Aussagen in Kap. 2 und 3 mit Literatur belegen  
- [ ] 2.2.2 Primärquellen für Kerndefinitionen  
- [ ] 2.2.3 Forschungsstand (3.7) klar strukturieren:  
        „Bekannt → Lücke → Beitrag der Arbeit“

## 2.3 Sprachliche Konsistenz
- [ ] 2.3.1 Anglizismen: zweisprachige Einführung, danach ein Begriff  
- [ ] 2.3.2 Einheitliche Terminauswahl („Slot“, „Scheduled Slot“, „Due Date“)  
- [ ] 2.3.3 „Delay/Lateness/Tardiness“ trennscharf  
- [ ] 2.3.4 Keine Überschriften mit „und“ – alle prüfen & überarbeiten  
- [ ] 2.3.5 Einheitlicher wissenschaftlicher Stil (keine Füllwörter, keine Buzzwords)

## 2.4 Tempusregeln (global)
- [ ] 2.4.1 Theorie im Präsens  
- [ ] 2.4.2 Methodik im Präsens  
- [ ] 2.4.3 Ergebnisse im Perfekt/Präteritum (konsequent)  
- [ ] 2.4.4 Diskussion im Präsens  

---

# 3. METHODE & MODELL (KAPITEL 4)
## 3.1 Struktur von 4.3 (Dispatcher-Teil)
- [ ] 3.1.1 4.3.3 neu gliedern (ein großer Abschnitt ohne 4. Ebene)  
- [ ] 3.1.2 RL-Unterpunkte in Fließtext integrieren  
- [ ] 3.1.3 Wiederholungen aus Kap. 3 eliminieren

## 3.2 Abbildungen erstellen & einbinden
- [ ] 3.2.1 Schichtenarchitektur (4.1)  
- [ ] 3.2.2 Simulierte Engstelle (4.2)  
- [ ] 3.2.3 Zustands-/Ereignisdiagramm (4.2.1)

## 3.3 Szenarien
- [ ] 3.3.1 Szenario-Portfolio (A–L) in 4.2.3 klar darstellen  
- [ ] 3.3.2 RL-Evaluation nur für A/B/H klar begründen  
- [ ] 3.3.3 Technischen Grund: Observation-Shape-Mismatch erläutern  
- [ ] 3.3.4 Abgrenzung im Methodik- und Ergebnis-Kapitel wiederholen

## 3.4 Heuristiken, MIP, RL
- [ ] 3.4.1 Heuristiken formal knapp beschreiben (Pseudocode kurz)  
- [ ] 3.4.2 MIP-Formulierung vollständig & präzise (Constraints + Zielfunktion)  
- [ ] 3.4.3 Receding Horizon klar erklären  
- [ ] 3.4.4 RL-Observation Space exakt (Dimensionen, Normalisierung)  
- [ ] 3.4.5 RL-Aktionsraum beschreiben  
- [ ] 3.4.6 Rewardfunktion präzise erklären  
- [ ] 3.4.7 Trainingsstrategien (4.3.3.5) neu formulieren  
- [ ] 3.4.8 Reproduzierbarkeit (Seeds / Logging / Configs)

## 3.5 Evaluationsdesign (4.4)
- [ ] 3.5.1 Jede KPI mit Forschungsfrage begründen  
- [ ] 3.5.2 KPI-Definitionen formal korrekt  
- [ ] 3.5.3 throughput → utilization überall korrigieren  
- [ ] 3.5.4 Szenarienwahl logisch und transparent darlegen  

---

# 4. ERGEBNISSE & DISKUSSION
## 4.1 Kapitel 5 – Ergebnisse
- [ ] 4.1.1 Keine Interpretation in 5.1/5.2  
- [ ] 4.1.2 5.3 deutlich weniger beschreibend, mehr Musteranalyse  
- [ ] 4.1.3 Plots/Tabellen einheitlich, Achsen konsistent  

## 4.2 Kapitel 6 – Diskussion
- [ ] 4.2.1 Einleitung für Kapitel 6 ergänzen  
- [ ] 4.2.2 Forschungsfrage präzise beantworten  
- [ ] 4.2.3 Methodische Bewertung realistisch (keine Übertreibung)  
- [ ] 4.2.4 Grenzen (6.4) in Fließtextabsätzen formulieren  
- [ ] 4.2.5 Grenzen sprachlich straffen, Logik beibehalten  
- [ ] 4.2.6 Ausblick realistisch, basierend auf Ergebnissen  

---

# 5. FORMAT & FORMALIA
## 5.1 Tabellen & Abbildungen
- [ ] 5.1.1 Tabellenlayout vereinheitlichen  
- [ ] 5.1.2 Einheitliche Abstände, Schriftgrößen  
- [ ] 5.1.3 Einheitliche Bildunterschriften („Abb. 4.1 …“)  
- [ ] 5.1.4 Tabellenüberschriften korrekt über der Tabelle  
- [ ] 5.1.5 Quellen unter Tabellen: „Quelle: Eigene Darstellung“  

## 5.2 Code & Variablennamen
- [ ] 5.2.1 Monospace nur verwenden für exakte Funktions-/Variablennamen  
- [ ] 5.2.2 Code selbst nur in den Anhängen  
- [ ] 5.2.3 Variablennamen global konsistent (r_i, d_i, p_i, C_i)

## 5.3 Abkürzungen
- [ ] 5.3.1 Abkürzungsverzeichnis vollständig  
- [ ] 5.3.2 Jede Abkürzung einmal explizit eingeführt  

---

# 6. ANHÄNGE
- [ ] 6.1 Anhänge A–D prüfen: Redundanz entfernen  
- [ ] 6.2 Pseudocode vereinheitlichen  
- [ ] 6.3 Szenariodaten ggf. komprimieren  
- [ ] 6.4 Codeauszüge sinnvoll kürzen  
- [ ] 6.5 KI-Nutzung korrekt im Anhang dokumentieren  

---

# 7. FINALE ABSCHLUSSKONTROLLE
- [ ] 7.1 Abkürzungsverzeichnis vollständig  
- [ ] 7.2 Tabellen- und Abbildungsverzeichnis vollständig  
- [ ] 7.3 Anhänge korrekt referenziert  
- [ ] 7.4 Quellenverzeichnis auf Vollständigkeit & Format prüfen  
- [ ] 7.5 Eigenständigkeitserklärung prüfen  
- [ ] 7.6 PDF-Export testen: Seitenzahlen, Verzeichnisse, Umbrüche  
