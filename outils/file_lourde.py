"""File d'attente des outils lourds (ouïe, vue, mouvement).
La machine n'a que quelques cœurs : au-delà de 2 analyses à la fois, tout rame
(20/12 : 6 en même temps = charge 23 sur 4 cœurs, 15 min au lieu de 2).
Usage, au début d'un outil :  import file_lourde; file_lourde.attendre()
"""
import fcntl, os, sys, time

PLACES = max(1, (os.cpu_count() or 4) // 2)
DOSSIER = "/tmp/file_lourde"
_garde = None


def attendre(nom=""):
    if any(a in ("-h", "--help") for a in sys.argv):
        return
    global _garde
    os.makedirs(DOSSIER, exist_ok=True)
    debut, dit = time.time(), False
    while True:
        for k in range(PLACES):
            f = open(os.path.join(DOSSIER, f"place{k}.lock"), "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                _garde = f  # gardé ouvert jusqu'à la fin du programme
                limiter_coeurs()
                if dit:
                    print(f"⏳ {nom} : place libre après {time.time() - debut:.0f} s", file=sys.stderr)
                return
            except OSError:
                f.close()
        if not dit:
            print(f"⏳ {nom} : {PLACES} analyses lourdes déjà en cours, j'attends ma place…", file=sys.stderr)
            dit = True
        time.sleep(3)


def limiter_coeurs():
    """Chaque analyse ne prend que sa part des cœurs (sinon les calculs se marchent dessus)."""
    n = str(max(1, (os.cpu_count() or 4) // PLACES))
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[v] = n
    try:
        import torch
        torch.set_num_threads(int(n))
    except Exception:
        pass
    try:
        import cv2
        cv2.setNumThreads(int(n))
    except Exception:
        pass
