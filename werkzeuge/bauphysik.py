"""Bauphysik-Werkzeuge: U-Wert eines Bauteils aus seinen Schichten."""
import json
from pathlib import Path

# Pfad zum Ordner "daten" – egal, von wo aus das Programm gestartet wird
DATEN_ORDNER = Path(__file__).parent.parent / "daten"


def lade_materialien():
    """Liest die λ-Werte aus daten/materialien.json (ohne Kommentar-Einträge mit _)."""
    with open(DATEN_ORDNER / "materialien.json", encoding="utf-8") as f:
        daten = json.load(f)
    return {name: wert for name, wert in daten.items() if not name.startswith("_")}


def u_wert(schichten, rsi=0.13, rse=0.04):
    """
    Berechnet den U-Wert: U = 1 / (Rsi + Σ d/λ + Rse)

    schichten: Liste von Schichten (von innen nach aussen), z. B.
        [{"material": "beton_armiert", "dicke_m": 0.20},
         {"material": "eps", "dicke_m": 0.16},
         {"name": "Aussenputz", "lambda": 0.87, "dicke_m": 0.02}]
    rsi, rse: Wärmeübergangswiderstände innen/aussen in m²K/W
              (0.13 / 0.04 = Wand, horizontaler Wärmestrom)
    """
    materialien = lade_materialien()
    r_total = rsi + rse
    details = []

    for schicht in schichten:
        dicke = schicht["dicke_m"]

        # λ entweder direkt angegeben oder aus der Datenbank holen
        if "lambda" in schicht:
            lam = schicht["lambda"]
            name = schicht.get("name", "eigene Schicht")
        else:
            name = schicht["material"]
            if name not in materialien:
                raise ValueError(f"Material '{name}' unbekannt. Verfügbar: {', '.join(materialien)}")
            lam = materialien[name]

        if dicke <= 0 or lam <= 0:
            raise ValueError(f"Dicke und λ müssen grösser als 0 sein (Schicht: {name})")

        r = dicke / lam
        r_total += r
        details.append({"schicht": name, "dicke_m": dicke, "lambda_w_mk": lam, "r_m2k_w": round(r, 3)})

    return {
        "u_wert_w_m2k": round(1 / r_total, 3),
        "r_total_m2k_w": round(r_total, 3),
        "rsi": rsi,
        "rse": rse,
        "schichten": details,
    }
