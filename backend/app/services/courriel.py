"""Envoi de courriels par SMTP.

La bibliothèque standard suffit : aucune dépendance de plus, et n'importe quelle
boîte fait l'affaire. L'envoi part dans un fil d'exécution à part, sinon une
boîte lente figerait toutes les autres requêtes.
"""

import asyncio
import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.config import get_settings

logger = logging.getLogger(__name__)

DELAI = 15  # secondes


def _remettre(message: EmailMessage) -> None:
    settings = get_settings()
    # Google affiche ses mots de passe d'application par groupes de quatre
    # lettres : recopiés tels quels, les espaces feraient échouer la connexion.
    mot_de_passe = settings.smtp_password.strip()
    if settings.smtp_host.endswith("gmail.com"):
        mot_de_passe = mot_de_passe.replace(" ", "")

    contexte = ssl.create_default_context()
    if settings.smtp_port == 465:
        with smtplib.SMTP_SSL(
            settings.smtp_host, settings.smtp_port, timeout=DELAI, context=contexte
        ) as serveur:
            serveur.login(settings.smtp_user.strip(), mot_de_passe)
            serveur.send_message(message)
        return
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=DELAI) as serveur:
        serveur.starttls(context=contexte)
        serveur.login(settings.smtp_user.strip(), mot_de_passe)
        serveur.send_message(message)


async def envoyer(destinataire: str, sujet: str, texte: str) -> bool:
    """Envoie un courriel. Renvoie False plutôt que de lever : l'appelant décide."""
    settings = get_settings()
    if not settings.is_mail_configured:
        return False

    message = EmailMessage()
    message["From"] = f"FightConnect <{settings.mail_from.strip() or settings.smtp_user.strip()}>"
    message["To"] = destinataire
    message["Subject"] = sujet
    message.set_content(texte)

    try:
        await asyncio.to_thread(_remettre, message)
        return True
    except (OSError, smtplib.SMTPException) as error:
        # Ni l'adresse ni le contenu dans les journaux : le code y serait lisible.
        logger.warning("Courriel non envoyé : %s", type(error).__name__)
        return False
