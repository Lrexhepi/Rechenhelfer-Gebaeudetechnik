"""Lüftungs-Werkzeuge: Luftmenge und Kanaldimensionierung."""
import math

# Handelsübliche Rundrohr-Durchmesser in mm (Wickelfalzrohr)
NORM_DURCHMESSER_MM = [80, 100, 125, 160, 200, 250, 315, 400, 500, 630]


def luftmenge_co2(personen, co2_innen_ppm=1000, co2_aussen_ppm=420, co2_abgabe_l_h=18):
    """
    Wie viel Aussenluft braucht ein Raum, damit CO2 nicht über co2_innen_ppm steigt?

    Formel:  V̇ = G / (c_innen − c_aussen)
      G = CO2-Abgabe aller Personen in m³/h   (1 Person sitzend ≈ 18 l/h = 0.018 m³/h)
      c = CO2-Konzentration als Anteil         (1000 ppm = 1000 · 10⁻⁶ = 0.001)
    """
    # 1. Eingaben prüfen
    if personen <= 0:
        raise ValueError("Personenzahl muss grösser als 0 sein.")
    if co2_innen_ppm <= co2_aussen_ppm:
        raise ValueError("CO2 innen muss grösser sein als CO2 aussen.")

    # 2. G: CO2-Abgabe aller Personen, Liter → m³
    g_m3_h = personen * co2_abgabe_l_h / 1000

    # 3. ppm → Anteil, dann Volumenstrom
    differenz = (co2_innen_ppm - co2_aussen_ppm) / 1_000_000
    volumenstrom = g_m3_h / differenz

    # 4. Ergebnis zurückgeben
    return {
        "volumenstrom_m3_h": round(volumenstrom, 1),
        "pro_person_m3_h": round(volumenstrom / personen, 1),
    }


def kanal_dimensionierung(volumenstrom_m3_h, geschwindigkeit_m_s=3.0):
    """
    Welcher Rundkanal passt für einen Volumenstrom?

    Formeln:
      A = V̇ / v              (V̇ zuerst von m³/h in m³/s umrechnen)
      d = √(4·A / π)          (Kreisfläche nach d aufgelöst)
    """
    # 1. Eingaben prüfen
    if volumenstrom_m3_h <= 0 or geschwindigkeit_m_s <= 0:
        raise ValueError("Volumenstrom und Geschwindigkeit müssen grösser als 0 sein.")

    # 2. Theoretischer Durchmesser
    volumenstrom_m3_s = volumenstrom_m3_h / 3600
    flaeche_m2 = volumenstrom_m3_s / geschwindigkeit_m_s
    d_theoretisch_mm = math.sqrt(4 * flaeche_m2 / math.pi) * 1000

    # 3. Nächstgrösseren Normdurchmesser suchen
    d_gewaehlt_mm = None
    for d in NORM_DURCHMESSER_MM:
        if d >= d_theoretisch_mm:
            d_gewaehlt_mm = d
            break
    if d_gewaehlt_mm is None:
        raise ValueError(f"Kein Normrohr gross genug (nötig: {d_theoretisch_mm:.0f} mm). Mehrere Kanäle oder Rechteckkanal verwenden.")

    # 4. Tatsächliche Geschwindigkeit im gewählten Rohr
    flaeche_gewaehlt_m2 = math.pi * (d_gewaehlt_mm / 1000) ** 2 / 4
    v_tatsaechlich = volumenstrom_m3_s / flaeche_gewaehlt_m2

    # 5. Ergebnis zurückgeben
    return {
        "d_theoretisch_mm": round(d_theoretisch_mm),
        "d_gewaehlt_mm": d_gewaehlt_mm,
        "v_tatsaechlich_m_s": round(v_tatsaechlich, 2),
    }
EOF

# Test
python3 -c "
from werkzeuge.lueftung import luftmenge_co2, kanal_dimensionierung
print(luftmenge_co2(4))
print(kanal_dimensionierung(124.1))"