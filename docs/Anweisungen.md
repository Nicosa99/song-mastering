Aufgaben des Coding-Agenten
Implementiere und erweitere die oben beschriebene Mastering-Pipeline in Python (vorzugsweise als modulare Library + CLI-Tool).

Stelle sicher, dass die Logik idempotent ist:

Ein Track, der bereits gemastert ist, soll nicht versehentlich erneut aggressiv bearbeitet werden (z.B. Erkennung anhand von Dateinamen oder Metadaten).

Baue die Pipeline so, dass sie:

Als Stand-alone-Skript (python mastering_pipeline.py) läuft.

Leicht in andere Systeme integrierbar ist (Soultune-Backend, n8n, Cronjobs).

Coding-Guidelines
Nutze klare, rein funktionale Kernfunktionen:

separate_stems(input_file, output_dir) -> dict

process_stems(stem_paths, genre, settings) -> temp_mix_file

apply_loudnorm(input_file, output_file, settings) -> None

master_track(input_file, genre, config) -> output_file

Konfiguration:

Alle Genre-spezifischen Parameter (EQ-Gains, LRA, etc.) in einer zentralen Konfig-Struktur (z.B. JSON/YAML oder Python-Dict) halten.

Erlaube Override pro Track bzw. pro Batch-Job.

Fehlerbehandlung:

Wenn ein Stem fehlt oder Demucs fehlschlägt, fallback auf reines Stereo-Mastering (kein Stem-Processing).

Ausführliches Logging mit eindeutigen Fehlercodes, damit Jobs automatisiert überwacht werden können.

Erweiterbarkeit
Der Coding-Agent soll die Pipeline so programmieren, dass du später leicht weitere Schritte ergänzen kannst, z.B.:

De-Esser nur auf Vocals.

Stereobreiten-Kontrolle (Mid/Side Processing) auf den High-Frequenzen.

Alternative Mastering-Methoden:

Referenz-basierte Mastering-Tools wie matchering (Lautheits-/Tonalitätsanpassung an Referenztracks).

Externe Mastering-APIs (z.B. als Fallback oder Vergleichslauf).

