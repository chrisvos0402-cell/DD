# Linux Systeemmonitor (Double Diamond)

Een eenvoudige maar uitgebreide **Linux systeemmonitor** in Python.  
Dit project is mijn gekozen hoofdproject voor fase 3 en 4 van de Double Diamond-opdracht, omdat ik deze code het beste begrijp en goed kan uitleggen/uitbreiden.

De monitor toont live informatie over je systeem in de terminal en kan metingen optioneel opslaan naar een CSV-bestand.

## Wat de applicatie doet

- Toont **CPU-gebruik** (met aantal fysieke/logische cores)
- Toont **RAM-gebruik** (totaal, gebruikt, beschikbaar)
- Toont **schijfgebruik** van een gekozen pad (totaal, gebruikt, vrij)
- Toont **uptime** en **load average** (1/5/15 minuten)
- Geeft een **waarschuwing** wanneer CPU/RAM/schijf boven een instelbare drempel komt
- Verversing op een instelbaar interval
- Logging naar CSV kan **aan of uit** worden gezet in de code

## Projectstructuur

```text
DD/
├── .gitignore
├── README.md
├── requirements.txt
├── src/
│   └── monitor.py          # Uitgebreide/eindversie (hoofdscripts)
├── systeemmonitor/
│   └── main.py             # Eerste prototype (fase 3 experiment)
└── sorteer/
    └── main.py             # Ander experiment/prototype (fase 3)
```

## Vereisten

- Linux (getest op Linux Mint)
- Python 3.10+ (of nieuwer)
- Python-package: `psutil`

## Installatie (lokaal op Linux)

Open een terminal in de projectmap:

```bash
cd /home/christian/projecten/dubble-dimond/DD
python3 -m pip install -r requirements.txt
```

## Gebruik

### Monitor starten

```bash
cd /home/christian/projecten/dubble-dimond/DD
python3 src/monitor.py
```

Stoppen met `Ctrl+C`.

## Instellingen aanpassen (in de code)

De instellingen staan bovenaan in `src/monitor.py` in het blok `INSTELLINGEN`.

```python
PAD = str(Path.home())     # Welk pad/schijf gemeten wordt
INTERVAL = 2.0             # Aantal seconden tussen metingen
DREMPEL = 80.0             # Waarschuwing vanaf dit percentage
LOGGING_AAN = True         # True = CSV aan, False = CSV uit
LOG_BESTAND = "metingen.csv"  # Naam van het CSV-bestand
```

### Wat je hiermee kunt instellen

- **`PAD`**: welke map/schijf je wilt meten (bijvoorbeeld `"/"` of `str(Path.home())`)
- **`INTERVAL`**: hoe vaak de monitor ververst (in seconden)
- **`DREMPEL`**: wanneer de monitor `WAARSCHUWING` toont
- **`LOGGING_AAN`**: CSV-logging aan/uit
- **`LOG_BESTAND`**: bestandsnaam voor de metingen

## CSV-logging (aan/uit)

- Zet `LOGGING_AAN = False` als je **geen** CSV-bestand wilt.
- Zet `LOGGING_AAN = True` als je metingen wilt opslaan.

Als logging aan staat, wordt er een bestand `metingen.csv` gemaakt in de map waar je het commando uitvoert.  
Nieuwe metingen worden onderaan het bestand toegevoegd.

Voorbeeld: start de monitor vanuit de projectmap, dan komt het bestand hier:
`/home/christian/projecten/dubble-dimond/DD/metingen.csv`

## Double Diamond (korte onderbouwing)

### Fase 3 - Develop (wat ik heb uitgeprobeerd)
- Eerste prototype gebouwd (`systeemmonitor/main.py`) om CPU/RAM/schijf live te tonen.
- Een apart experiment gemaakt (`sorteer/main.py`) om met Python bestanden automatisch te sorteren.
- De systeemmonitor gekozen als hoofdproject omdat ik die logica beter begrijp.
- De monitor uitgebreid met:
  - instelbare instellingen in de code (pad/interval/drempel/logging)
  - waarschuwingen bij hoge belasting
  - extra info (uptime, load average, cores)
  - CSV-logging voor testresultaten/bewijs
  - foutafhandeling bij ongeldige instellingen of een niet-bestaand pad

### Fase 4 - Deliver (wat opgeleverd wordt)
- Een werkende, stabiele CLI-applicatie (`src/monitor.py`)
- Duidelijke installatie- en gebruiksinstructies (deze README)
- Bewijs van iteratie door prototypes en de verbeterde eindversie
- Eenvoudig te testen door de monitor te starten en (optioneel) CSV-logging aan te zetten

## Bekende beperkingen

- De monitor is een **CLI-app** (geen grafische interface).
- CPU/RAM/schijf zijn de kernmetingen; temperaturen of netwerkgebruik worden (nog) niet gemeten.
- Voor logging naar CSV wordt het bestand lokaal aangemaakt in de map waar je het commando uitvoert.

## Mogelijke verbeteringen (als er meer tijd is)

- Netwerkgebruik (upload/download per seconde) tonen
- Proceslijst/top 5 processen op CPU- of RAM-gebruik
- Kleuren in de terminal voor waarschuwingen
- Export naar JSON naast CSV
- Eenvoudige GUI-versie (bijv. met Tkinter)
