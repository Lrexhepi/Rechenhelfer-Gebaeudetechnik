# Rechenhelfer Gebäudetechnik

Python-Werkzeuge für typische Überschlagsrechnungen in der Gebäudetechnik (HLK/Bauphysik), angelehnt an Schweizer Normen (SIA 384.201, SN EN 12831).

Ziel: Die Rechenwerkzeuge sollen später von einem KI-Agenten aufgerufen werden, damit man Fragen wie *„Welche Heizlast hat dieses Einfamilienhaus in Zürich und was kostet eine Wärmepumpe im Jahr?“* in normaler Sprache stellen kann. Der Agent rechnet dann nachvollziehbar mit echten Formeln, statt zu schätzen.

> 🚧 **Projekt in Arbeit.** Die Rechenwerkzeuge funktionieren. Agent, Tests und Beispiele werden gerade aufgebaut.

## Funktionen

| Bereich | Funktion | Was sie berechnet |
|---|---|---|
| Bauphysik | `u_wert()` | U-Wert eines Bauteils aus seinen Schichten: `U = 1 / (Rsi + Σ d/λ + Rse)` |
| Heizlast | `heizlast()` | Transmissions- und Lüftungsverluste, inkl. Wärmebrückenzuschlag, Korrekturfaktoren (Erdreich, unbeheizt) und Wärmerückgewinnung |
| Energie | `heizwaermebedarf()` | Jahres-Heizwärmebedarf über Heizgradtage |
| Energie | `waermepumpe_strom()` | Strombedarf und Kosten einer Wärmepumpe über die Jahresarbeitszahl (JAZ) |
| Lüftung | `luftmenge_co2()` | Benötigte Aussenluftmenge, damit ein CO₂-Grenzwert eingehalten wird |
| Lüftung | `kanal_dimensionierung()` | Passender Normdurchmesser für Rundkanäle und tatsächliche Luftgeschwindigkeit |

Klimadaten (Norm-Aussentemperatur, Heizgradtage) für 9 Schweizer Orte und λ-Werte für gängige Baustoffe liegen in `daten/`.

## Beispiel

```python
from werkzeuge.bauphysik import u_wert
from werkzeuge.heizlast import heizlast
from werkzeuge.energie import heizwaermebedarf, waermepumpe_strom
from werkzeuge.lueftung import luftmenge_co2, kanal_dimensionierung

# U-Wert: 20 cm Stahlbeton + 16 cm EPS
u_wert([{"material": "beton_armiert", "dicke_m": 0.20},
        {"material": "eps", "dicke_m": 0.16}])["u_wert_w_m2k"]
# → 0.19 W/m²K

# Heizlast → Jahresbedarf → Wärmepumpe (Standort Zürich)
h = heizlast([{"name": "Wand", "u_wert": 0.2, "flaeche_m2": 120}],
             volumen_m3=400, ort="Zürich")
q = heizwaermebedarf(h["heizlast_w"], h["delta_t_k"], ort="Zürich")
waermepumpe_strom(q["heizwaermebedarf_kwh"], jaz=3.5, strompreis_chf_kwh=0.30)
# → {'strom_kwh': 2285, 'kosten_chf': 685}

# Lüftung: Sitzungszimmer mit 4 Personen
luftmenge_co2(4)                 # → 124.1 m³/h
kanal_dimensionierung(124.1)     # → Ø 125 mm, 2.81 m/s
```

Alle Funktionen geben ein Dictionary mit Zwischenwerten zurück (z. B. Verluste pro Bauteil), damit man jedes Ergebnis nachprüfen kann.

## Projektstruktur

```
werkzeuge/     Rechenfunktionen (Bauphysik, Heizlast, Energie, Lüftung)
daten/         Klimadaten Schweiz, Materialkennwerte
agent/         KI-Agent, der die Werkzeuge aufruft        (in Arbeit)
prompts/       System-Prompt für den Agenten              (in Arbeit)
tests/         Tests der Rechenwerkzeuge                  (in Arbeit)
beispiele/     Beispielgebäude als JSON                   (in Arbeit)
```

## Verwendung

Benötigt Python 3.10+, keine externen Pakete.

```bash
git clone https://github.com/Lrexhepi/Rechenhelfer-Gebaeudetechnik.git
cd Rechenhelfer-Gebaeudetechnik
python3 -c "from werkzeuge.lueftung import luftmenge_co2; print(luftmenge_co2(4))"
```

## Nächste Schritte

- [ ] KI-Agent mit Tool-Calling für die Rechenwerkzeuge
- [ ] Tests mit Handrechnungen als Referenz
- [ ] Beispielprojekt Einfamilienhaus durchrechnen
- [ ] Kommandozeilen-Einstieg über `main.py`

## Hinweis

Die Berechnungen sind **vereinfacht** und die Kennwerte in `daten/` sind Richtwerte zum Lernen. Für echte Projekte gelten die aktuellen SIA-Normen und Herstellerangaben.
