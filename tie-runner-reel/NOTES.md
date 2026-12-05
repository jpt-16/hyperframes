# Notes and gaps (tie-runner-reel)
- Whisper: huggingface.co is blocked here, so no Whisper transcript. Caption timing uses Kokoro's own per-word timings from the generated audio. The captions still run word by word, with the active word in #D62828.
- Voice: Kokoro am_michael at 1.05 (the only deadpan-sounding male voice that fit). One voice reads everything, including the dialogue lines, so I added short tags ("Ump says", "Your boy says") that are not in your script. I also split a few sentences. Full text and times are in script.txt.
- Length: 42.0 s, not 41. The script is about 38 s of speech at speed 1.05.
- Timings drift from your brief: the script finishes sooner than the scene windows, so each scene starts earlier (the rule reading starts at 26.2 s, not 30 s). The hook text returns at 40.7 s for the loop.
- Page counter is a gag, not a real count of the rulebook's pages. "THE RULE" card is a paraphrase of the script, not the official rule text.
- Sound: no HeyGen sign-in, so local SFX plus synthesized page swish, womp and ding; generated music bed under the voice. No shader transitions from the registry; cuts use GSAP white flashes.
- Preview Studio started with npx hyperframes preview --background.
