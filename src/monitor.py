#!/usr/bin/env python3
"""Linux systeemmonitor (CLI).

Een uitgebreide versie van het eerste prototype. Toont CPU-, RAM- en
schijfinformatie, geeft waarschuwingen bij hoge belasting en kan optioneel
meetwaarden loggen naar een CSV-bestand.
"""

from __future__ import annotations

import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import psutil


# ============================================================================
# INSTELLINGEN
# ============================================================================
# Hieronder staan alle instellingen die je kan aanpassen.
# ============================================================================

# PAD = het pad waarvan de schijfruimte gemeten wordt.
PAD = str(Path.home())

# INTERVAL = aantal seconden tussen twee metingen (wachttijd in de loop).
INTERVAL = 2.0

# DREMPEL = grens in procenten voor een waarschuwing(moet tussen de 0 en 100 zijn).
DREMPEL = 80.0

# LOGGING_AAN = schakelaar voor het wegschrijven van metingen naar een bestand.
LOGGING_AAN = True

# LOG_BESTAND = naam (of volledig pad) van het CSV-bestand voor de logging.
LOG_BESTAND = "metingen.csv"

# ============================================================================
# EINDE INSTELLINGEN - hieronder begint de werking van het script
# ============================================================================


def formaat_bytes(aantal_bytes: float) -> str:
    """Zet bytes om naar een leesbare eenheid (GB)."""
    # Bytes omrekenen naar GB met twee cijfers achter de komma.
    gib = aantal_bytes / (1024 ** 3)
    return f"{gib:.2f} GB"


def lees_systeeminfo(pad: str) -> dict:
    # RAM en schijfgegevens van het opgegeven pad ophalen.
    ram = psutil.virtual_memory()
    schijf = psutil.disk_usage(pad)

    # CPU-gebruik en het aantal cores ophalen.
    cpu = psutil.cpu_percent(interval=None)
    cores_logisch = psutil.cpu_count(logical=True) or 0
    cores_fysiek = psutil.cpu_count(logical=False) or 0

    # Uptime in seconden berekenen sinds de opstart.
    uptime_seconden = max(0, time.time() - psutil.boot_time())

    # Load average ophalen; op sommige systemen bestaat dit niet.
    load1, load5, load15 = (0.0, 0.0, 0.0)
    try:
        load1, load5, load15 = psutil.getloadavg()
    except (AttributeError, OSError):
        pass

    # Alles gebundeld teruggeven als dictionary.
    return {
        "tijd": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu": cpu,
        "cores_fysiek": cores_fysiek,
        "cores_logisch": cores_logisch,
        "ram_percent": ram.percent,
        "ram_totaal": ram.total,
        "ram_gebruikt": ram.used,
        "ram_beschikbaar": ram.available,
        "schijf_pad": pad,
        "schijf_percent": schijf.percent,
        "schijf_totaal": schijf.total,
        "schijf_gebruikt": schijf.used,
        "schijf_vrij": schijf.free,
        "uptime_seconden": uptime_seconden,
        "load1": load1,
        "load5": load5,
        "load15": load15,
    }


def formaat_uptime(seconden: float) -> str:
    """Zet uptime in seconden om naar een korte tekst zoals '1u 2m'."""
    # Seconden opdelen in dagen, uren en minuten.
    totaal = int(seconden)
    dagen, rest = divmod(totaal, 86400)
    uren, rest = divmod(rest, 3600)
    minuten, _ = divmod(rest, 60)

    # Alleen de relevante delen tonen.
    delen = []
    if dagen:
        delen.append(f"{dagen}d")
    delen.append(f"{uren}u")
    delen.append(f"{minuten}m")
    return " ".join(delen)


def status_label(percentage: float, drempel: float) -> str:
    """Geeft 'WAARSCHUWING' terug als een waarde boven de drempel zit, anders 'OK'."""
    # Label bepalen op basis van de ingestelde drempel.
    if percentage >= drempel:
        return "WAARSCHUWING"
    return "OK"


def maak_scherm(info: dict, drempel: float, log_pad: Path | None) -> str:
    """Maakt de volledige tekst die in de terminal getoond wordt."""
    # Alle schermregels verzamelen en daarna aan elkaar plakken.
    regels = [
        "=== Linux Systeemmonitor ===",
        f"Tijd: {info['tijd']}",
        f"Uptime: {formaat_uptime(info['uptime_seconden'])}",
        f"Load average (1/5/15 min): {info['load1']:.2f} / {info['load5']:.2f} / {info['load15']:.2f}",
        "",
        f"CPU gebruik: {info['cpu']:.1f}% [{status_label(info['cpu'], drempel)}]",
        f"CPU cores: {info['cores_fysiek']} fysiek / {info['cores_logisch']} logisch",
        "",
        f"RAM gebruik: {info['ram_percent']:.1f}% [{status_label(info['ram_percent'], drempel)}]",
        f"RAM totaal: {formaat_bytes(info['ram_totaal'])}",
        f"RAM gebruikt: {formaat_bytes(info['ram_gebruikt'])}",
        f"RAM beschikbaar: {formaat_bytes(info['ram_beschikbaar'])}",
        "",
        f"Schijf pad: {info['schijf_pad']}",
        f"Schijf gebruik: {info['schijf_percent']:.1f}% [{status_label(info['schijf_percent'], drempel)}]",
        f"Schijf totaal: {formaat_bytes(info['schijf_totaal'])}",
        f"Schijf gebruikt: {formaat_bytes(info['schijf_gebruikt'])}",
        f"Schijf vrij: {formaat_bytes(info['schijf_vrij'])}",
        "",
        f"Drempel voor waarschuwing: {drempel:.0f}%",
        f"Logging naar CSV: {'aan (' + str(log_pad) + ')' if log_pad else 'uit'}",
        "Druk op Ctrl+C om te stoppen.",
        "============================",
    ]
    return "\n".join(regels)


def schrijf_csv(info: dict, csv_pad: Path) -> None:
    """Schrijft één meting weg naar een CSV-bestand en maakt de kopregel aan als het bestand nog niet bestaat."""
    # Map aanmaken en onthouden of het bestand al bestaat.
    csv_pad.parent.mkdir(parents=True, exist_ok=True)
    bestand_bestaat = csv_pad.exists()

    # Vaste volgorde van de kolommen in het CSV-bestand.
    velden = [
        "tijd",
        "cpu",
        "ram_percent",
        "ram_gebruikt",
        "ram_beschikbaar",
        "schijf_pad",
        "schijf_percent",
        "schijf_gebruikt",
        "schijf_vrij",
        "load1",
        "load5",
        "load15",
    ]

    # Meting achteraan toevoegen; kopregel alleen bij een nieuw bestand.
    with csv_pad.open("a", newline="", encoding="utf-8") as bestand:
        schrijver = csv.DictWriter(bestand, fieldnames=velden)
        if not bestand_bestaat:
            schrijver.writeheader()
        schrijver.writerow({veld: info[veld] for veld in velden})


def main() -> int:
    """Start de monitor, controleert de invoer en toont steeds opnieuw de metingen."""
    # Instellingen overnemen in lokale variabelen.
    interval = INTERVAL
    drempel = DREMPEL
    meetpad = str(Path(PAD).expanduser())
    log_pad = Path(LOG_BESTAND) if LOGGING_AAN else None

    # Instellingen controleren voordat de monitor start.
    if interval <= 0:
        print("Fout: INTERVAL moet groter zijn dan 0.", file=sys.stderr)
        return 2
    if not 0 <= drempel <= 100:
        print("Fout: DREMPEL moet tussen 0 en 100 liggen.", file=sys.stderr)
        return 2
    if not Path(meetpad).exists():
        print(f"Fout: pad bestaat niet: {meetpad}", file=sys.stderr)
        return 2

    # Eerste meting zodat de CPU-waarde meteen klopt.
    psutil.cpu_percent(interval=None)

    try:
        # Blijven meten tot de gebruiker op Ctrl+C drukt.
        while True:
            time.sleep(interval)

            # Meten en het scherm verversen.
            info = lees_systeeminfo(meetpad)
            scherm = maak_scherm(info, drempel, log_pad)
            sys.stdout.write("\033[H\033[J")
            sys.stdout.write(scherm + "\n")
            sys.stdout.flush()

            # Alleen loggen als logging aan staat.
            if log_pad is not None:
                schrijf_csv(info, log_pad)
    except KeyboardInterrupt:
        print("\nMonitor gestopt door gebruiker.")
        return 0


# main() alleen starten als dit bestand direct gedraaid wordt.
if __name__ == "__main__":
    raise SystemExit(main())
