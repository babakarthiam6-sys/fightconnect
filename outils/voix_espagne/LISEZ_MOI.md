# Voix espagnoles (24/12/2026)

Règle : on ne fabrique plus une voix espagnole « inventée » (accent étranger). On part d'enregistrements donnés par de vrais Espagnols.

- Dave, es_ES, CC0 : https://github.com/OHF-Voice/voice-datasets
- Corpus Sharvard, voix de femme, CC BY 3.0 (toujours citer) : https://datashare.ed.ac.uk/handle/10283/574
- Moteur : Qwen3-TTS 1.7B Base (Apache-2.0), dans /root/venv_qwen
- Test : `accent.py FICHIER es`, puis `lid/juge2.py` (SpeechBrain VoxLingua107, Apache-2.0)
