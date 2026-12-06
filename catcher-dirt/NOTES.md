# Catcher blocks a ball in the dirt: silent build (28.0 s)
- MP4: renders/catcher-dirt.mp4 (1080x1920, 30 fps, H.264+AAC, effects-only audio). Voiceover NOT included; none supplied, no synthetic voice generated.
- Captions are timed to a natural read and must be retimed to the real voiceover (see CUES.md). The last line (21 words) needs ~5 s, so captions for it start at 23.0 s.
- The red "reach" line is an illustration, not data. The pitch is a modelled 79 mph bounce, not a measured one.
- Rebuild: python3 tools/physics.py; python3 build.py; node render_par.js . <chunks> 30 28 90 <port>
