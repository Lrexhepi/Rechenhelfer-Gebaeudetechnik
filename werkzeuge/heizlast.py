"""Heizlast-Werkzeug (vereinfacht, angelehnt an SIA 384.201 / SN EN 12831)."""
import json
from pathlib import Path

DATEN_ORDNER = Path(__file__).parent.parent / "daten"

KORREKTURFAKTOR = {
    "aussen": 1.0,      # Wand, Dach, Fenster gegen Aussenluft
    "erdreich": 0.5,    # Boden/Wand gegen Erdreich
    "unbeheizt": 0.5,   # gegen unbeheizten Keller, Estrich, Garage
}

RHO_CP_LUFT = 0.34  # Wh/(m³·K): Wärmekapazität von 1 m³ Luft


def lade_klima(ort):
    """Holt Norm-Aussentemperatur und Heizgradtage für einen Ort aus daten/klima.json."""
    with open(DATEN_ORDNER / "klima.json", encoding="utf-8") as f:
        klima = json.load(f)
    schluessel = ort.lower().replace("ü", "ue").replace(".", "").replace(" ", "_")
    if schluessel not in klima:
        orte = [k for k in klima if not k.startswith("_")]
        raise ValueError(f"Ort '{ort}' unbekannt. Verfügbar: {', '.join(orte)}")
    return klima[schluessel]


def heizlast(bauteile, volumen_m3, innentemperatur_c=20.0, aussentemperatur_c=None,
             ort=None, luftwechsel_pro_h=0.5, wrg_wirkungsgrad=0.0,
             waermebruecken_zuschlag=0.05, energiebezugsflaeche_m2=None):
    """Heizlast = Transmissionsverluste + Lüftungsverluste."""
    if aussentemperatur_c is None:
        if ort is None:
            raise ValueError("Entweder aussentemperatur_c oder ort angeben.")
        aussentemperatur_c = lade_klima(ort)["norm_aussentemperatur_c"]

    delta_t = innentemperatur_c - aussentemperatur_c
    if delta_t <= 0:
        raise ValueError("Innentemperatur muss höher sein als Aussentemperatur.")
    if not 0 <= wrg_wirkungsgrad < 1:
        raise ValueError("wrg_wirkungsgrad muss zwischen 0 und 1 liegen (z. B. 0.8).")

    h_t = 0.0
    details = []
    for b in bauteile:
        lage = b.get("lage", "aussen")
        if lage not in KORREKTURFAKTOR:
            raise ValueError(f"Lage '{lage}' unbekannt. Erlaubt: {', '.join(KORREKTURFAKTOR)}")
        h = (b["u_wert"] + waermebruecken_zuschlag) * b["flaeche_m2"] * KORREKTURFAKTOR[lage]
        h_t += h
        details.append({"bauteil": b.get("name", "?"), "lage": lage, "verlust_w": round(h * delta_t)})

    volumenstrom_m3_h = luftwechsel_pro_h * volumen_m3
    h_v = RHO_CP_LUFT * volumenstrom_m3_h * (1 - wrg_wirkungsgrad)

    phi_t = h_t * delta_t
    phi_v = h_v * delta_t
    phi_total = phi_t + phi_v

    ergebnis = {
        "heizlast_kw": round(phi_total / 1000, 2),
        "heizlast_w": round(phi_total),
        "transmission_w": round(phi_t),
        "lueftung_w": round(phi_v),
        "delta_t_k": delta_t,
        "aussentemperatur_c": aussentemperatur_c,
        "aussenluft_m3_h": round(volumenstrom_m3_h),
        "bauteile": details,
        "hinweis": "Vereinfachte Berechnung, ersetzt keine normgerechte Heizlast nach SIA 384.201.",
    }
    if energiebezugsflaeche_m2:
        ergebnis["spezifisch_w_m2"] = round(phi_total / energiebezugsflaeche_m2, 1)
    return ergebnis
