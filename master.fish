#!/usr/bin/env fish

# SoulTune Easy Master Script for Fish Shell
# Nutzung: ./master.fish input/Mein_Song.wav [genre]

set -l script_dir (dirname (status filename))
set -l project_root (realpath $script_dir)

# 1. Virtual Environment check/activate
if test -f "$project_root/venv/bin/activate.fish"
    source "$project_root/venv/bin/activate.fish"
else
    echo "Fehler: venv nicht gefunden. Bitte installiere die Engine zuerst."
    exit 1
end

# 2. PYTHONPATH setzen
set -gx PYTHONPATH $PYTHONPATH "$project_root/src"

set -l input_path $argv[1]
set -l genre_override $argv[2]

if test -z "$input_path"
    echo "Nutzung: ./master.fish path/to/song.wav [genre]"
    exit 1
end

# 3. Output-Name automatisch generieren, falls nur Input gegeben
set -l filename (basename "$input_path")
set -l output_path "output/mastered_$filename"

echo "--- SoulTune Mastering Start ---"
echo "Input:  $input_path"
echo "Output: $output_path"

# 4. Engine aufrufen
if test -n "$genre_override"
    python3 "$project_root/src/mastering_pipeline/cli.py" \
      --input "$input_path" \
      --output "$output_path" \
      --genre "$genre_override" \
      --device cpu
else
    # Automatische Genre-Erkennung nutzen
    python3 "$project_root/src/mastering_pipeline/cli.py" \
      --input "$input_path" \
      --output "$output_path" \
      --device cpu
end

if test $status -eq 0
    echo "--- Mastering erfolgreich abgeschlossen! ---"
    echo "Datei: $output_path"
else
    echo "--- Fehler beim Mastering ---"
end
