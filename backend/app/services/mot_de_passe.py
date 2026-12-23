"""Revenir dans son compte quand on a oublié son mot de passe.

Deux chemins, un seul écran :

- un **code à six chiffres** envoyé par courriel, valable un quart d'heure ;
- un **code de secours** remis à l'inscription, à garder. Il ne dépend d'aucun
  service extérieur : il marche même quand l'envoi de courriels n'est pas
  configuré ou que la boîte de la personne n'existe plus.

Les deux sont stockés hachés, comme un mot de passe : ils en ont le pouvoir.
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.i18n import t
from app.security import hash_password, verify_password
from app.services import courriel

# Ni 0, O, 1, I, L : un code se recopie à la main, parfois depuis un papier.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
LONGUEUR_SECOURS = 12

VALIDITE = timedelta(minutes=15)
# Un double appui ne doit pas envoyer deux codes, dont le premier serait mort.
ENTRE_DEUX_ENVOIS = timedelta(seconds=60)
FENETRE = timedelta(hours=1)
ENVOIS_MAX = 5


def _maintenant() -> datetime:
    return datetime.now(timezone.utc)


def _utc(valeur: datetime) -> datetime:
    return valeur.replace(tzinfo=timezone.utc) if valeur.tzinfo is None else valeur


def nouveau_code_de_secours() -> str:
    """Douze caractères au hasard, par groupes de quatre pour se relire."""
    brut = "".join(secrets.choice(ALPHABET) for _ in range(LONGUEUR_SECOURS))
    return "-".join(brut[i : i + 4] for i in range(0, LONGUEUR_SECOURS, 4))


def _normaliser(code: str) -> str:
    """Tirets, espaces et minuscules ne comptent pas."""
    return "".join(c for c in code.upper() if c.isalnum())


def empreinte(code: str) -> str:
    return hash_password(_normaliser(code))


async def envoyer_code(database: AsyncIOMotorDatabase, email: str) -> None:
    """Envoie un code si le compte existe et si le dernier envoi est assez ancien.

    Ne renvoie rien : l'appelant ne doit pas pouvoir dire si le compte existe.
    """
    if await database.users.find_one({"email": email}, {"_id": 1}) is None:
        return

    maintenant = _maintenant()
    demande = await database.password_resets.find_one({"email": email})
    recents = [
        _utc(envoi)
        for envoi in (demande or {}).get("sent_at", [])
        if maintenant - _utc(envoi) < FENETRE
    ]
    if len(recents) >= ENVOIS_MAX:
        return
    if recents and maintenant - max(recents) < ENTRE_DEUX_ENVOIS:
        return

    code = f"{secrets.randbelow(1_000_000):06d}"
    parti = await courriel.envoyer(
        email, t("courriel.code_sujet"), t("courriel.code_texte", code=code)
    )
    if not parti:
        return
    await database.password_resets.update_one(
        {"email": email},
        {
            "$set": {
                "code_hash": hash_password(code),
                "expires_at": maintenant + VALIDITE,
                "sent_at": [*recents, maintenant],
                "purge_at": maintenant + FENETRE,
            }
        },
        upsert=True,
    )


async def code_reconnu(
    database: AsyncIOMotorDatabase, user: dict[str, Any], code: str
) -> str | None:
    """Renvoie « courriel », « secours », ou None si le code ne vaut rien."""
    propre = _normaliser(code)

    if len(propre) == 6 and propre.isdigit():
        demande = await database.password_resets.find_one({"email": user["email"]})
        if (
            demande
            and demande.get("code_hash")
            and _utc(demande["expires_at"]) > _maintenant()
            and verify_password(propre, demande["code_hash"])
        ):
            return "courriel"
        return None

    if len(propre) == LONGUEUR_SECOURS and user.get("recovery_hash"):
        if verify_password(propre, user["recovery_hash"]):
            return "secours"
    return None


async def changer(
    database: AsyncIOMotorDatabase, user: dict[str, Any], mot_de_passe: str, moyen: str
) -> str | None:
    """Pose le nouveau mot de passe et ferme les autres sessions.

    Un code de secours ne sert qu'une fois : le suivant est renvoyé, à montrer
    tout de suite.
    """
    changements: dict[str, Any] = {
        "password_hash": hash_password(mot_de_passe),
        # À la seconde, comme l'heure d'émission d'un jeton : celui qu'on remet
        # juste après serait sinon refusé, « antérieur » de quelques millièmes.
        "password_changed_at": _maintenant().replace(microsecond=0),
    }
    code = nouveau_code_de_secours() if moyen == "secours" else None
    if code:
        changements["recovery_hash"] = empreinte(code)

    await database.users.update_one({"_id": user["_id"]}, {"$set": changements})
    # Le code envoyé meurt, le compteur d'envois reste : effacer la demande
    # permettrait de faire repartir les envois de zéro.
    await database.password_resets.update_one({"email": user["email"]}, {"$unset": {"code_hash": ""}})
    return code
