1. Umgebung & Dependencies
Zielumgebung: Linux-Server (CLI), Python 3.x, FFmpeg, Demucs.

Pflicht-Tools:

ffmpeg (inkl. loudnorm, anequalizer, pan, amix).

demucs (oder Wrapper wie remucs) zur Stem-Trennung in vocals.wav, drums.wav, bass.wav, other.wav.

Python-Pakete:

demucs (optional, wenn Integration direkt in Python).

ffmpeg-python für höheren Komfort beim Bauen komplexer Filter-Graphs.

Die Pipeline muss sowohl mit CPU-only Demucs als auch mit GPU-beschleunigtem Demucs funktionieren, falls eine CUDA-GPU verfügbar ist.

2. Dateistruktur & Benennung
Eingangsordner (konfigurierbar, z.B. ./input/):

Enthält Stereo-WAVs oder -FLACs, z.B. songname_genre.wav.

Arbeitsordner für Stems:

Standard-Pattern von Demucs nutzen: ./stems/htdemucs/<basename>/{vocals,drums,bass,other}.wav.

Ausgangsordner, z.B. ./output/:

Enthält final gemasterte Tracks als WAV (z.B. 24 Bit, 44.1 kHz) und optional als MP3/OGG.

3. Pipeline-Schritte (generisch)
Input-Analyse

Genre aus Dateinamen, Metadaten oder expliziten Parametern bestimmen (genre="house" | "techno" | "goa" | "soul" | "rap" | "reggae").

Prüfen, ob Stems vorhanden sind; falls nicht, optional Demucs laufen lassen.

Stem-Separation (optional, aber bevorzugt)

Demucs auf den Stereo-Mix anwenden, um 4 Stems zu erzeugen: vocals, drums, bass, other.

Pfade sauber zurückgeben, damit die nächste Stufe sie verwenden kann.

Genre-spezifische Processing-Regeln Elektronische Genres (House, Techno, Goa):

Bass:

Bass-Stem auf Mono zwingen:

z.B. via FFmpeg pan=1c|c0=0.5*c0+0.5*c1.

Optional sanftes Low-Shelf-EQ für mehr Druck (z.B. +1–2 dB um 60–80 Hz).

Drums:

Kickbetonung durch EQ (Peak bei ca. 60 Hz etwas anheben).

Vocals:

Präsenz im Bereich 2–4 kHz leicht anheben, um durch den Mix zu schneiden.

Stereo:

Seitenkanal im Low-End (z.B. < 120–150 Hz) stark reduzieren, damit Basszentriert bleibt, Rest darf breit sein.

Organische Genres (Soul, Reggae, Rap/RnB):

Bass:

Kann Stereo bleiben; Fokus eher auf Kontrolle (leichte Kompression, Low-Shelf für Wärme).

Vocals:

Harshness um 4–6 kHz etwas absenken, um KI-Härte zu entschärfen.

Other/Instrumente:

Dezente High-Shelf-Absenkung gegen metallische KI-Artefakte.

Stereo:

Stereo-Feld nicht zu aggressiv beschneiden; eher breites, warmes Bild.

Mixing mit Stems

Stems via amix zusammenführen:

Anzahl Inputs = 4, Normalisierung optional.

Lautstärkebalance der Stems:

Genreabhängige Gewichtung (z.B. elektronische Musik: Drums/Bass dominanter, Soul: Vocals dominanter).

Optional: Multiband-Kompression auf dem Summensignal (kann später ergänzt werden).

Lautheits-Normalisierung (Mastering)

Standard: EBU R128-kompatible Normalisierung über loudnorm.

Zielwerte (konfigurierbar, Default):

I = -14.0 LUFS

TP = -1.0 dB

LRA = 7.0 für House/Techno/Goa, LRA = 11.0 für Soul/Reggae/Rap.

Der Agent soll (optional) ein Zwei-Pass-Verfahren unterstützen:

Pass 1: loudnorm mit print_format=json laufen lassen, Werte auslesen (Input-Loudness, etc.).

Pass 2: loudnorm mit diesen Werten als feste Parameter erneut anwenden, um lineare Korrektur zu erhalten.

Export

Default: pcm_s24le, ar=44100.

Optional zusätzliche Exporte:

flac (lossless) und/oder mp3 mit z.B. 320 kbps.

Dateiüberschreibung und Logging:

Bestehende Dateien nur überschreiben, wenn explizit gewünscht.

Pro Track eine Log-Datei mit angewendeten Parametern (Genre, EQ-Settings, LUFS-Before/After).
