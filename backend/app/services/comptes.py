"""Suppression d'un compte.

Pourquoi ce fichier existe
--------------------------

Apple refuse depuis 2022 toute application qui permet de créer un compte sans
permettre de le supprimer, depuis l'application elle-même, sans écrire à
personne (règle 5.1.1(v)). Google exige la même chose, doublée d'une adresse web
accessible sans installer l'application. Ne pas l'avoir n'est pas un manque de
finition : c'est un rejet à la première soumission, et un retrait si la règle
change après coup.

Ce qui est effacé, et ce qui ne peut pas l'être
------------------------------------------------

Le compte disparaît : identité, email, mot de passe, jeton d'appareil, profil
sportif. Ce qui appartient **aussi à quelqu'un d'autre** ne disparaît pas, il
est rendu anonyme :

- Les **messages** restent dans le fil de l'autre personne. Les effacer
  trouerait une conversation dont elle est copropriétaire, et effacerait la
  preuve d'un abus qu'elle vient peut-être de signaler.
- Les **avis** restent attachés au partenaire noté. Un partenaire qui accumule
  de mauvais avis pourrait sinon les faire disparaître en supprimant les comptes
  de ceux qui les ont écrits.
- Les **demandes passées** restent dans l'historique de l'autre partie, sans
  quoi son propre historique de séances deviendrait faux.

Dans les trois cas, le lien vers la personne est coupé : plus de nom, plus
d'email, plus d'identifiant réutilisable. C'est la ligne que trace le RGPD entre
effacement et anonymisation, et elle tombe au bon endroit ici.

L'argent passe avant les données
--------------------------------

Pour chaque séance à venir, les paiements ouverts sont fermés chez Stripe et les
paiements aboutis remboursés, puis la demande est annulée, et seulement ensuite
le compte est effacé. Si Stripe échoue en route, rien n'est effacé : la personne
peut réessayer sans avoir perdu un centime. Une séance payée ne bloque donc plus
la suppression ; seul un paiement encore entre les mains de la banque le fait.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.routers.bookings import check_open_payments, has_ended, release_payments
from app.services.chat import registry

# Ce qui remplace un nom effacé dans l'historique des paiements. Volontairement
# lisible : une chaîne vide laisserait croire à un bug d'affichage.
NOM_SUPPRIME = "Compte supprimé"


async def _demandes_a_fermer(
    database: AsyncIOMotorDatabase, user_id: ObjectId
) -> list[dict[str, Any]]:
    """Demandes encore vivantes dont la personne est l'une des deux parties.

    Une séance acceptée déjà passée est laissée telle quelle : elle a eu lieu,
    l'autre partie peut encore la clôturer et le partenaire doit être payé.
    """
    curseur = database.bookings.find(
        {
            "$or": [{"requester_id": user_id}, {"partner_id": user_id}],
            "status": {"$in": ["pending", "accepted"]},
        }
    )
    return [
        demande
        async for demande in curseur
        if not (demande.get("status") == "accepted" and has_ended(demande))
    ]


async def supprimer_le_compte(
    database: AsyncIOMotorDatabase, user: dict[str, Any]
) -> dict[str, Any]:
    """Rend l'argent, efface le compte, anonymise ce qui appartient à d'autres."""
    user_id: ObjectId = user["_id"]
    demandes = await _demandes_a_fermer(database, user_id)

    # 1. Premier passage, sans rien modifier : un paiement en cours de
    #    traitement ou un Stripe injoignable doit arrêter la suppression avant
    #    le moindre remboursement, plutôt qu'au milieu.
    for demande in demandes:
        await check_open_payments(database, demande)

    # 2. L'argent, séance par séance, avant le statut. Un paiement qui
    #    aboutirait malgré tout sur une demande annulée (Payment Sheet encore
    #    ouverte chez l'autre) est remboursé par le webhook.
    annulees = 0
    for demande in demandes:
        if not await release_payments(database, demande):
            # Commencée entre-temps et payée : elle a lieu, le partenaire doit
            # être payé, on ne l'annule pas.
            continue
        await database.bookings.update_one(
            {"_id": demande["_id"]},
            {
                "$set": {
                    "status": "cancelled",
                    "cancelled_at": datetime.now(timezone.utc),
                    "cancelled_by_deletion": True,
                }
            },
        )
        annulees += 1

    # 3. Les paiements restent, pour la comptabilité, sans le nom du partenaire.
    comme_partenaire = [
        demande["_id"]
        async for demande in database.bookings.find({"partner_id": user_id}, {"_id": 1})
    ]
    if comme_partenaire:
        # L'identifiant du compte Connect reste : un remboursement tardif
        # reprend l'argent sur ce compte, et il faut pouvoir retrouver qui le
        # doit si son solde devient négatif.
        await database.payments.update_many(
            {"booking_id": {"$in": comme_partenaire}},
            {
                "$set": {
                    "partner_name": NOM_SUPPRIME,
                    "partner_stripe_account_id": user.get("stripe_account_id"),
                }
            },
        )
        # Les avis reçus décrivent une personne qui n'est plus là.
        await database.reviews.delete_many({"booking_id": {"$in": comme_partenaire}})

    # 4. Les messages restent dans le fil de l'autre, sans leur auteur.
    messages = await database.messages.update_many(
        {"sender_id": user_id}, {"$set": {"sender_deleted": True}}
    )

    # 5. Les avis laissés restent attachés au partenaire noté, sans auteur.
    avis = await database.reviews.update_many(
        {"author_id": user_id},
        {"$set": {"author_deleted": True}, "$unset": {"author_id": ""}},
    )

    # 6. Les blocages et les tentatives de connexion n'ont plus d'objet.
    await database.blocks.delete_many({"$or": [{"blocker_id": user_id}, {"blocked_id": user_id}]})
    await database.login_attempts.delete_many({"email": user.get("email")})
    await database.password_resets.delete_many({"email": user.get("email")})

    # 7. Le compte lui-même disparaît. Aucun `$set` : le document est retiré, et
    #    avec lui l'email, le mot de passe, les vidéos et le jeton d'appareil.
    await database.users.delete_one({"_id": user_id})
    await registry.close_all(str(user_id))

    return {
        "supprime": True,
        "demandes_annulees": annulees,
        "messages_anonymises": int(messages.modified_count),
        "avis_anonymises": int(avis.modified_count),
    }
