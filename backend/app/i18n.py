"""Messages de l'API, en français, en espagnol et en anglais.

Le serveur répond dans la langue demandée par l'en-tête `Accept-Language`, et
retombe sur le français quand il ne reconnaît rien. La langue voyage dans une
variable de contexte plutôt que d'être passée à chaque fonction : un message
d'erreur peut naître au fond d'un service, à cinq appels du routeur, et lui
faire traverser cette distance en paramètre alourdirait toutes les signatures
pour un seul usage.
"""

from __future__ import annotations

from contextvars import ContextVar
from typing import Any

LANGUE_PAR_DEFAUT = "fr"
LANGUES = ("fr", "es", "en")

_langue: ContextVar[str] = ContextVar("langue", default=LANGUE_PAR_DEFAUT)

MESSAGES: dict[str, dict[str, str]] = {
    # Comptes
    "compte.email_pris": {
        "fr": "Un compte existe déjà avec cet email.",
        "en": "An account already exists with this email.",
        "es": "Ya existe una cuenta con este correo.",
    },
    "compte.identifiants_invalides": {
        "fr": "Email ou mot de passe incorrect.",
        "en": "Incorrect email or password.",
        "es": "Correo o contraseña incorrectos.",
    },
    "compte.decharge_obligatoire": {
        "fr": "La décharge de responsabilité doit être acceptée.",
        "en": "You must accept the liability waiver.",
        "es": "Debes aceptar el descargo de responsabilidad.",
    },
    "compte.trop_de_tentatives": {
        "fr": "Trop de tentatives. Réessayez dans quelques minutes.",
        "en": "Too many attempts. Try again in a few minutes.",
        "es": "Demasiados intentos. Vuelve a probar en unos minutos.",
    },
    "compte.code_invalide": {
        "fr": "Ce code n’est pas valable ou n’est plus valable. Vérifiez votre email et le code.",
        "en": "This code is wrong or has expired. Check your email address and the code.",
        "es": "Este código no es válido o ha caducado. Revisa tu correo y el código.",
    },
    "compte.mot_de_passe_faux": {
        "fr": "Mot de passe incorrect.",
        "en": "Incorrect password.",
        "es": "Contraseña incorrecta.",
    },
    "courriel.code_sujet": {
        "fr": "Votre code FightConnect",
        "en": "Your FightConnect code",
        "es": "Tu código de FightConnect",
    },
    "courriel.code_texte": {
        "fr": (
            "Votre code pour changer de mot de passe : {code}\n\n"
            "Il est valable 15 minutes. Ne le donnez à personne : FightConnect ne vous le demandera jamais.\n"
            "Vous n’avez rien demandé ? Ignorez ce message, votre mot de passe ne change pas."
        ),
        "en": (
            "Your code to change your password: {code}\n\n"
            "It works for 15 minutes. Do not share it: FightConnect will never ask you for it.\n"
            "Did not ask for this? Ignore this message, your password stays the same."
        ),
        "es": (
            "Tu código para cambiar la contraseña: {code}\n\n"
            "Vale durante 15 minutos. No se lo des a nadie: FightConnect nunca te lo pedirá.\n"
            "¿No lo has pedido tú? Ignora este mensaje, tu contraseña no cambia."
        ),
    },
    "systeme.base_injoignable": {
        "fr": "Les comptes ne sont pas accessibles pour le moment. Réessayez dans quelques minutes.",
        "en": "Accounts are not available right now. Try again in a few minutes.",
        "es": "Las cuentas no están disponibles en este momento. Vuelve a probar en unos minutos.",
    },
    "compte.introuvable": {
        "fr": "Utilisateur introuvable.",
        "en": "User not found.",
        "es": "Usuario no encontrado.",
    },
    "compte.mot_de_passe_requis": {
        "fr": "Confirmez votre mot de passe pour supprimer votre compte.",
        "en": "Confirm your password to delete your account.",
        "es": "Confirma tu contraseña para eliminar tu cuenta.",
    },
    "compte.profil_incomplet": {
        "fr": "Renseignez votre discipline et votre tarif avant de vous rendre disponible.",
        "en": "Set your discipline and your rate before making yourself available.",
        "es": "Indica tu disciplina y tu precio antes de ponerte disponible.",
    },
    "compte.valeur_inconnue": {
        "fr": "Valeur inconnue pour {champ} : {valeur}.",
        "en": "Unknown value for {champ}: {valeur}.",
        "es": "Valor desconocido para {champ}: {valeur}.",
    },
    "compte.pays_inconnu": {
        "fr": "Pays inconnu : {valeur}.",
        "en": "Unknown country: {valeur}.",
        "es": "País desconocido: {valeur}.",
    },
    "compte.devise_inconnue": {
        "fr": "Devise non prise en charge : {valeur}.",
        "en": "Unsupported currency: {valeur}.",
        "es": "Moneda no admitida: {valeur}.",
    },
    "compte.tarif_trop_eleve": {
        "fr": "Tarif trop élevé : au plus {plafond} {devise} par round.",
        "en": "Rate too high: at most {plafond} {devise} per round.",
        "es": "Precio demasiado alto: como máximo {plafond} {devise} por asalto.",
    },
    # Sécurité
    "securite.cible_inconnue": {
        "fr": "Type de signalement inconnu : {valeur}.",
        "en": "Unknown report target: {valeur}.",
        "es": "Tipo de denuncia desconocido: {valeur}.",
    },
    "securite.motif_inconnu": {
        "fr": "Motif de signalement inconnu : {valeur}.",
        "en": "Unknown report reason: {valeur}.",
        "es": "Motivo de denuncia desconocido: {valeur}.",
    },
    "securite.pas_soi_meme": {
        "fr": "On ne peut pas se signaler ni se bloquer soi-même.",
        "en": "You cannot report or block yourself.",
        "es": "No puedes denunciarte ni bloquearte a ti mismo.",
    },
    "securite.bloque": {
        "fr": "Vous ne pouvez pas contacter cette personne.",
        "en": "You cannot contact this person.",
        "es": "No puedes contactar con esta persona.",
    },
    # Recherche
    "recherche.filtre_inconnu": {
        "fr": "{label} inconnu : {valeur}.",
        "en": "Unknown {label}: {valeur}.",
        "es": "{label}: valor desconocido ({valeur}).",
    },
    "recherche.filtre.sport": {"fr": "Sport", "en": "Discipline", "es": "Deporte"},
    "recherche.filtre.niveau": {"fr": "Niveau", "en": "Level", "es": "Nivel"},
    "recherche.filtre.poids": {"fr": "Catégorie de poids", "en": "Weight class", "es": "Categoría de peso"},
    "partenaire.introuvable": {
        "fr": "Partenaire introuvable.",
        "en": "Partner not found.",
        "es": "Compañero no encontrado.",
    },
    # Demandes
    "demande.introuvable": {"fr": "Demande introuvable.", "en": "Request not found.", "es": "Solicitud no encontrada."},
    "demande.pas_la_votre": {
        "fr": "Cette demande ne vous appartient pas.",
        "en": "This request is not yours.",
        "es": "Esta solicitud no es tuya.",
    },
    "demande.pas_pour_vous": {
        "fr": "Cette demande ne vous est pas adressée.",
        "en": "This request was not sent to you.",
        "es": "Esta solicitud no va dirigida a ti.",
    },
    "demande.pas_concerne": {
        "fr": "Cette demande ne vous concerne pas.",
        "en": "This request does not concern you.",
        "es": "No participas en esta solicitud.",
    },
    "demande.deja_traitee": {
        "fr": "Cette demande a déjà été traitée.",
        "en": "This request has already been handled.",
        "es": "Esta solicitud ya se ha respondido.",
    },
    "demande.annulation_impossible": {
        "fr": "Cette demande ne peut plus être annulée.",
        "en": "This request can no longer be cancelled.",
        "es": "Esta solicitud ya no se puede cancelar.",
    },
    "demande.soi_meme": {
        "fr": "On ne peut pas se réserver soi-même.",
        "en": "You cannot book yourself.",
        "es": "No puedes reservarte a ti mismo.",
    },
    "demande.partenaire_indisponible": {
        "fr": "Ce partenaire n’est pas disponible en ce moment.",
        "en": "This partner is not available right now.",
        "es": "Este compañero no está disponible en este momento.",
    },
    "demande.tarif_absent": {
        "fr": "Ce partenaire n’a pas encore fixé son tarif.",
        "en": "This partner has not set a rate yet.",
        "es": "Este compañero aún no ha fijado su precio.",
    },
    "demande.date_invalide": {
        "fr": "Date invalide : format ISO 8601 attendu.",
        "en": "Invalid date: ISO 8601 format expected.",
        "es": "Fecha no válida: se espera el formato ISO 8601.",
    },
    "demande.date_passee": {
        "fr": "La séance doit être programmée dans le futur.",
        "en": "The session must be scheduled in the future.",
        "es": "La sesión debe ser en una fecha futura.",
    },
    "demande.cloture_impossible": {
        "fr": "Seule une demande acceptée peut être clôturée.",
        "en": "Only an accepted request can be closed.",
        "es": "Solo se puede cerrar una solicitud aceptada.",
    },
    "demande.pas_encore_passee": {
        "fr": "La séance n’a pas encore eu lieu.",
        "en": "The session has not taken place yet.",
        "es": "La sesión aún no ha tenido lugar.",
    },
    # Paiements
    "paiement.en_cours": {
        "fr": "Un paiement est en cours de traitement par la banque. Réessayez une fois qu’il sera terminé.",
        "en": "A payment is being processed by the bank. Try again once it has completed.",
        "es": "El banco está procesando un pago. Vuelve a intentarlo cuando haya terminado.",
    },
    "paiement.stripe_muet": {
        "fr": "Un paiement est encore ouvert et Stripe ne répond pas. Réessayez dans quelques minutes.",
        "en": "A payment is still open and Stripe is not responding. Try again in a few minutes.",
        "es": "Hay un pago abierto y Stripe no responde. Vuelve a intentarlo en unos minutos.",
    },
    "paiement.stripe_refuse_annulation": {
        "fr": "Stripe a refusé l’annulation du paiement : {raison}",
        "en": "Stripe refused to cancel the payment: {raison}",
        "es": "Stripe ha rechazado la cancelación del pago: {raison}",
    },
    # Galerie vidéo
    "video.nature_inconnue": {
        "fr": "Nature de vidéo inconnue : {valeur}.",
        "en": "Unknown video type: {valeur}.",
        "es": "Tipo de vídeo desconocido: {valeur}.",
    },
    "video.lien_refuse": {
        "fr": "Lien non reconnu. Collez une vidéo YouTube, TikTok ou Instagram (publication ou réel).",
        "en": "Link not recognised. Paste a YouTube, TikTok or Instagram video (post or reel).",
        "es": "Enlace no reconocido. Pega un vídeo de YouTube, TikTok o Instagram (publicación o reel).",
    },
    "video.deja_la": {
        "fr": "Cette vidéo est déjà dans votre galerie.",
        "en": "This video is already in your gallery.",
        "es": "Este vídeo ya está en tu galería.",
    },
    "video.galerie_pleine": {
        "fr": "Votre galerie est pleine ({n} vidéos). Retirez-en une d’abord.",
        "en": "Your gallery is full ({n} videos). Remove one first.",
        "es": "Tu galería está llena ({n} vídeos). Quita uno primero.",
    },
    "video.introuvable": {
        "fr": "Cette vidéo n’est pas dans votre galerie.",
        "en": "This video is not in your gallery.",
        "es": "Este vídeo no está en tu galería.",
    },
    "video.ordre_invalide": {
        "fr": "L’ordre envoyé ne correspond pas à votre galerie.",
        "en": "The order sent does not match your gallery.",
        "es": "El orden enviado no coincide con tu galería.",
    },
    "paiement.stripe_absent": {
        "fr": "Le paiement est indisponible : STRIPE_SECRET_KEY n’est pas configurée.",
        "en": "Payment is unavailable: STRIPE_SECRET_KEY is not configured.",
        "es": "Pago no disponible: falta configurar STRIPE_SECRET_KEY.",
    },
    "paiement.webhook_absent": {
        "fr": "STRIPE_WEBHOOK_SECRET n’est pas configuré.",
        "en": "STRIPE_WEBHOOK_SECRET is not configured.",
        "es": "Falta configurar STRIPE_WEBHOOK_SECRET.",
    },
    "paiement.signature_invalide": {
        "fr": "Signature Stripe invalide.",
        "en": "Invalid Stripe signature.",
        "es": "Firma de Stripe no válida.",
    },
    "paiement.deja_paye": {
        "fr": "Cette séance est déjà payée.",
        "en": "This session is already paid.",
        "es": "Esta sesión ya está pagada.",
    },
    "paiement.gratuite": {
        "fr": "Cette séance est gratuite.",
        "en": "This session is free.",
        "es": "Esta sesión es gratuita.",
    },
    "paiement.pas_acceptee": {
        "fr": "Le partenaire n’a pas encore accepté cette demande.",
        "en": "The partner has not accepted this request yet.",
        "es": "El compañero aún no ha aceptado esta solicitud.",
    },
    "paiement.versements_absents": {
        "fr": (
            "Ce partenaire n’a pas encore configuré ses versements. "
            "La séance n’est pas encore payable."
        ),
        "en": (
            "This partner has not set up payouts yet. "
            "The session cannot be paid for."
        ),
        "es": "Este compañero aún no ha configurado sus cobros. La sesión todavía no se puede pagar.",
    },
    "paiement.stripe_refuse_paiement": {
        "fr": "Stripe a refusé la création du paiement : {raison}",
        "en": "Stripe refused to create the payment: {raison}",
        "es": "Stripe ha rechazado la creación del pago: {raison}",
    },
    "paiement.stripe_refuse_compte": {
        "fr": "Stripe a refusé la création du compte : {raison}",
        "en": "Stripe refused to create the account: {raison}",
        "es": "Stripe ha rechazado la creación de la cuenta: {raison}",
    },
    "paiement.stripe_refuse_lien": {
        "fr": "Stripe a refusé la création du lien : {raison}",
        "en": "Stripe refused to create the link: {raison}",
        "es": "Stripe ha rechazado la creación del enlace: {raison}",
    },
    "paiement.stripe_refuse_remboursement": {
        "fr": "Stripe a refusé le remboursement : {raison}",
        "en": "Stripe refused the refund: {raison}",
        "es": "Stripe ha rechazado el reembolso: {raison}",
    },
    # Avis et discussion
    "avis.trop_tot": {
        "fr": "Attendez que la séance ait eu lieu pour laisser un avis.",
        "en": "Wait until the session has taken place to leave a review.",
        "es": "Espera a que la sesión haya tenido lugar para dejar una opinión.",
    },
    "avis.pas_l_auteur": {
        "fr": "Seule la personne qui a réservé peut laisser un avis.",
        "en": "Only the person who booked can leave a review.",
        "es": "Solo quien ha reservado puede dejar una opinión.",
    },
    "avis.deja_donne": {
        "fr": "Vous avez déjà laissé un avis.",
        "en": "You have already left a review.",
        "es": "Ya has dejado una opinión.",
    },
    "discussion.interlocuteur_introuvable": {
        "fr": "Interlocuteur introuvable.",
        "en": "Recipient not found.",
        "es": "Destinatario no encontrado.",
    },
    "discussion.signale": {
        "fr": "Ce message n’a pas été envoyé : il a été signalé par la modération.",
        "en": "This message was not sent: moderation flagged it.",
        "es": "Este mensaje no se ha enviado: la moderación lo ha marcado.",
    },
    "discussion.contournement": {
        "fr": (
            "Les paiements passent par l’application : c’est ce qui vous protège "
            "tous les deux en cas d’annulation ou de litige."
        ),
        "en": (
            "Payments go through the app: that is what protects you both "
            "in case of a cancellation or a dispute."
        ),
        "es": "Los pagos se hacen en la aplicación: es lo que os protege a los dos si hay una cancelación o un problema.",
    },
}


def choisir_langue(accept_language: str | None) -> str:
    """Retient la première langue connue de l'en-tête `Accept-Language`.

    L'en-tête ressemble à « fr-CH,fr;q=0.9,en;q=0.8 ». On ne trie pas par
    qualité : l'ordre d'écriture suffit en pratique, et lire « fr-CH » comme
    « fr » couvre les variantes régionales sans les énumérer.
    """
    if not accept_language:
        return LANGUE_PAR_DEFAUT
    for morceau in accept_language.split(","):
        code = morceau.split(";")[0].strip().lower()
        racine = code.split("-")[0]
        if racine in LANGUES:
            return racine
    return LANGUE_PAR_DEFAUT


def definir_langue(langue: str) -> None:
    _langue.set(langue if langue in LANGUES else LANGUE_PAR_DEFAUT)


def langue_courante() -> str:
    return _langue.get()


def t(cle: str, **parametres: Any) -> str:
    """Message traduit dans la langue de la requête en cours.

    Une clé absente se renvoie telle quelle plutôt que de lever : un texte
    d'erreur bizarre vaut mieux qu'une erreur 500 par-dessus l'erreur d'origine.
    """
    entree = MESSAGES.get(cle)
    if entree is None:
        return cle
    modele = entree.get(langue_courante()) or entree[LANGUE_PAR_DEFAUT]
    return modele.format(**parametres) if parametres else modele
