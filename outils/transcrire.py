#!/usr/bin/env python3
"""Transcription mot par mot sur la machine (faster-whisper, rien n'est envoyé en ligne).
Usage : transcrire.py <audio_ou_video> <sortie.json> [--modele small|large-v3-turbo] [--langue fr] [--debut s --fin s]
Sortie : {"langue":..,"proba":..,"mots":[{"mot","debut","fin","p"}],"segments":[{"debut","fin","texte"}]}"""
import argparse, json, os, subprocess, sys, tempfile

def extraire(src, debut=None, fin=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-y"]
    if debut is not None: cmd += ["-ss", str(debut)]
    cmd += ["-i", src]
    if fin is not None: cmd += ["-t", str(fin - (debut or 0))]
    cmd += ["-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    import numpy as np
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def transcrire(src, modele="small", langue=None, debut=None, fin=None, mots_cles=None):
    from faster_whisper import WhisperModel
    wav = extraire(src, debut, fin)
    m = WhisperModel(modele, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    segs, info = m.transcribe(wav, language=langue, word_timestamps=True, vad_filter=True,
                              initial_prompt=mots_cles, beam_size=5)
    off = debut or 0.0
    mots, segments = [], []
    for s in segs:
        segments.append({"debut": round(s.start + off, 2), "fin": round(s.end + off, 2), "texte": s.text.strip()})
        for w in (s.words or []):
            t = w.word.strip()
            if not t: continue
            mots.append({"mot": t, "debut": round(w.start + off, 2), "fin": round(w.end + off, 2), "p": round(w.probability, 2)})
    return {"langue": info.language, "proba": round(info.language_probability, 3), "mots": mots, "segments": segments}

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("src"); a.add_argument("sortie")
    a.add_argument("--modele", default="small"); a.add_argument("--langue", default=None)
    a.add_argument("--debut", type=float); a.add_argument("--fin", type=float)
    a.add_argument("--vocabulaire", default=None, help="mots à bien reconnaître (noms propres)")
    o = a.parse_args()
    r = transcrire(o.src, o.modele, o.langue, o.debut, o.fin, o.vocabulaire)
    json.dump(r, open(o.sortie, "w"), ensure_ascii=False, indent=1)
    print(f"{len(r['mots'])} mots · langue {r['langue']} ({r['proba']*100:.0f} %) · {o.sortie}")
