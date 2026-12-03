"""Energie-Werkzeuge: Jahres-Heizwärmebedarf und Wärmepumpen-Strom."""
from werkzeuge.heizlast import lade_klima   # Funktion aus heizlast.py wiederverwenden


def heizwaermebedarf(heizlast_w, delta_t_k, heizgradtage_kd=None, ort=None):
    """
    Jahres-Heizwärmebedarf über Heizgradtage (vereinfacht).

    Formeln:
      H = Φ / Δθ                    Wärmeverlust pro Kelvin in W/K
      Q = H · HGT · 24 / 1000       in kWh pro Jahr
          (· 24 weil HGT in Tagen, wir brauchen Stunden; / 1000 für Wh → kWh)

    heizgradtage_kd ODER ort angeben (dann aus klima.json über lade_klima(ort)).
    """
    # 1. Eingaben prüfen
    if heizlast_w <= 0 or delta_t_k <= 0:
        raise ValueError("Heizlast und Temperaturdifferenz müssen grösser als 0 sein.")

    # 2. Heizgradtage bestimmen
    if heizgradtage_kd is None:
        if ort is None:
            raise ValueError("Entweder heizgradtage_kd oder ort angeben.")
        heizgradtage_kd = lade_klima(ort)["heizgradtage_kd"]

    # 3. H: Wärmeverlust pro Kelvin
    h_w_k = heizlast_w / delta_t_k

    # 4. Q: Jahresenergie
    q_kwh = h_w_k * heizgradtage_kd * 24 / 1000

    # 5. Ergebnis zurückgeben
    return {
        "h_w_k": round(h_w_k, 1),
        "heizgradtage_kd": heizgradtage_kd,
        "heizwaermebedarf_kwh": round(q_kwh),
        "hinweis": "Interne und solare Gewinne nicht berücksichtigt, Wert eher zu hoch.",
    }


def waermepumpe_strom(waermebedarf_kwh, jaz=3.5, strompreis_chf_kwh=None):
    """
    Wie viel Strom braucht eine Wärmepumpe pro Jahr?

    Formel:
      Strom = Wärmebedarf / JAZ
      (JAZ = Jahresarbeitszahl: aus 1 kWh Strom macht die WP z. B. 3.5 kWh Wärme)

    Falls strompreis_chf_kwh angegeben: zusätzlich Kosten = Strom · Preis
    """
    # 1. Eingaben prüfen
    if waermebedarf_kwh < 0:
        raise ValueError("Wärmebedarf darf nicht negativ sein.")
    if jaz <= 1:
        raise ValueError("JAZ muss grösser als 1 sein (sonst schlechter als Elektroheizung).")

    # 2. Strom berechnen
    strom_kwh = waermebedarf_kwh / jaz

    # 3. Dictionary anlegen
    ergebnis = {"strom_kwh": round(strom_kwh)}

    # 4. Kosten nur, wenn ein Strompreis angegeben ist
    if strompreis_chf_kwh is not None:
        ergebnis["kosten_chf"] = round(strom_kwh * strompreis_chf_kwh)

    # 5. Ergebnis zurückgeben
    return ergebnis