# SoulTune Mastering Pipeline Documentation

## 1. Schnellstart (Empfohlen)

Ich habe ein Skript erstellt, das die Aktivierung und alle Pfade automatisch verwaltet. Das ist der einfachste Weg zu mastern.

### Einzelnen Track mastern
```fish
./master.fish input/dein_song.wav
```
*(Das Skript erstellt automatisch eine Datei in `output/mastered_...` und nutzt standardmäßig den CPU-Modus für maximale Stabilität.)*

### Mit Genre-Vorgabe
```fish
./master.fish input/Sunlit Steps.wav rap
```

---

## 2. Intelligente Genre-Erkennung

Die Engine erkennt das Genre jetzt automatisch anhand des Dateinamens. Du musst das Genre also nicht mehr manuell angeben, wenn einer der folgenden Begriffe im Namen vorkommt:

| Ziel-Profil | Erkannte Begriffe (Synonyme) |
| :--- | :--- |
| **rap** | rap, trap, hiphop, rnb, hip-hop |
| **house** | house, deep-house, slap-house |
| **techno** | techno, minimal |
| **goa** | goa, psytrance, psy |
| **reggae** | reggae, dancehall, dub |

---

## 3. Installation

Die Pipeline benötigt **Python 3.x** und **FFmpeg**.

### Virtuelle Umgebung einrichten

**Für Bash / Zsh:**
```bash
python -m venv venv
source venv/bin/activate
pip install -r src/requirements.txt
```

**Für Fish (deine Shell):**
```fish
python -m venv venv
source venv/bin/activate.fish
pip install -r src/requirements.txt
```

---

## 4. CLI-Befehle (Experten-Modus)

### Der "Perfekte" Master-Befehl (Template)
Falls du das Skript nicht nutzen willst, ist hier der manuelle Weg:
```fish
# 1. Virtual Environment aktivieren
source venv/bin/activate.fish

# 2. PYTHONPATH setzen
set -gx PYTHONPATH $PYTHONPATH (pwd)/src

# 3. Den Mastering-Befehl ausführen
python src/mastering_pipeline/cli.py \
  --input "input/song.wav" \
  --output "output/mastered_song.wav" \
  --genre rap \
  --device cpu \
  --debug
```

### Batch-Modus (Ganze Ordner)
Wenn du viele Dateien gleichzeitig mastern willst:
```fish
python src/mastering_pipeline/cli.py \
  --input input/ \
  --output output/ \
  --device cpu
```
*Hinweis: Bereits gemasterte Dateien werden automatisch übersprungen (Idempotenz).*

---

## 5. Genre-Konfiguration anpassen

Die Sound-Charakteristik wird in der Datei `src/mastering_pipeline/config/genres.yaml` definiert.

### Wichtige Parameter:
- **`bass` -> `eq_low_shelf`**: Steuert den Bass-Boost.
    - `gain`: Aktuell für Rap/Reggae auf `3.5` für starken "Wumms".
- **`stereo` -> `low_end_mono_freq`**: Frequenzen unterhalb dieses Werts (in Hz) werden mono summiert.
- **`loudnorm`**: Ziel-Lautheit (Standard: `-14.0 LUFS`).

---

## 6. Troubleshooting

- **GPU Fehler:** Nutze immer `--device cpu` (im `master.fish` bereits Standard).
- **Stems werden nicht gespeichert:** Stelle sicher, dass `torchcodec` installiert ist.
