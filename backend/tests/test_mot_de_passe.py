"""Mot de passe oublié : code par courriel, code de secours, sessions fermées."""

import re
from datetime import datetime, timedelta, timezone

import pytest
from pymongo.errors import DuplicateKeyError, ServerSelectionTimeoutError

from app.config import get_settings
from app.database import get_database
from app.main import create_app
from app.routers import auth
from app.security import create_access_token, is_token_revoked
from app.services import courriel, mot_de_passe
from httpx import ASGITransport, AsyncClient
from tests.conftest import register

OUBLI = "/api/v1/auth/password/forgot"
REINIT = "/api/v1/auth/password/reset"


@pytest.fixture(autouse=True)
def sans_attente(monkeypatch):
    monkeypatch.setattr(auth, "DUREE_OUBLI", 0)


@pytest.fixture
def boite(monkeypatch):
    """Boîte d'envoi factice : garde ce qui serait parti."""
    settings = get_settings()
    monkeypatch.setattr(settings, "smtp_user", "app@exemple.com")
    monkeypatch.setattr(settings, "smtp_password", "abcd efgh ijkl mnop")
    envois: list = []
    monkeypatch.setattr(courriel, "_remettre", envois.append)
    return envois


async def inscrire(client, email="jean@exemple.com"):
    reponse = await client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "Sparring1",
            "first_name": "Jean",
            "last_name": "Dupont",
            "discharge_accepted": True,
        },
    )
    assert reponse.status_code == 201
    return reponse.json()


def code_du_courriel(envois) -> str:
    return re.search(r"\b(\d{6})\b", envois[-1].get_content()).group(1)


async def connexion(client, mot="Sparring1", email="jean@exemple.com"):
    return await client.post("/api/v1/auth/login", json={"email": email, "password": mot})


async def test_l_inscription_remet_un_code_de_secours_jamais_garde_en_clair(client, database):
    corps = await inscrire(client)

    assert re.fullmatch(r"[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}", corps["recovery_code"])
    compte = await database.users.find_one({"email": "jean@exemple.com"})
    assert corps["recovery_code"].replace("-", "") not in str(compte)
    # Il ne ressort plus jamais ensuite.
    assert "recovery" not in str((await connexion(client)).json()["user"])


async def test_le_code_de_secours_change_le_mot_de_passe_et_connecte(client):
    corps = await inscrire(client)

    # Recopié à la main : minuscules, espaces, sans tirets.
    saisi = corps["recovery_code"].lower().replace("-", " ")
    reponse = await client.post(
        REINIT, json={"email": "Jean@exemple.com", "code": saisi, "password": "Nouveau22"}
    )

    assert reponse.status_code == 200, reponse.text
    entetes = {"Authorization": f"Bearer {reponse.json()['access_token']}"}
    assert (await client.get("/api/v1/auth/me", headers=entetes)).status_code == 200
    assert (await connexion(client, "Nouveau22")).status_code == 200
    assert (await connexion(client, "Sparring1")).status_code == 401


async def test_un_code_de_secours_ne_sert_qu_une_fois_et_le_suivant_marche(client):
    premier = (await inscrire(client))["recovery_code"]
    envoi = {"email": "jean@exemple.com", "code": premier, "password": "Nouveau22"}
    suivant = (await client.post(REINIT, json=envoi)).json()["recovery_code"]

    assert suivant and suivant != premier
    assert (await client.post(REINIT, json=envoi)).status_code == 400
    assert (await client.post(REINIT, json={**envoi, "code": suivant})).status_code == 200


async def test_changer_de_mot_de_passe_ferme_les_autres_sessions(client, database):
    corps = await inscrire(client)
    ancien = {"Authorization": f"Bearer {corps['access_token']}"}
    # Une session ouverte la veille : le contrôle est à la seconde près.
    await client.post(
        REINIT,
        json={
            "email": "jean@exemple.com",
            "code": corps["recovery_code"],
            "password": "Nouveau22",
        },
    )
    await database.users.update_one(
        {}, {"$set": {"password_changed_at": datetime.now(timezone.utc) + timedelta(seconds=5)}}
    )

    assert (await client.get("/api/v1/auth/me", headers=ancien)).status_code == 401


def test_un_jeton_remis_juste_apres_le_changement_reste_bon():
    jeton = create_access_token("abc")
    maintenant = datetime.now(timezone.utc).replace(microsecond=0)

    assert not is_token_revoked(jeton, {})
    assert not is_token_revoked(jeton, {"password_changed_at": maintenant - timedelta(seconds=1)})
    # MongoDB rend des dates sans fuseau : elles sont en temps universel.
    assert is_token_revoked(
        jeton, {"password_changed_at": (maintenant + timedelta(seconds=2)).replace(tzinfo=None)}
    )


async def test_sans_courriel_configure_l_ecran_l_apprend_sans_promesse(client):
    await inscrire(client)

    reponse = await client.post(OUBLI, json={"email": "jean@exemple.com"})

    assert reponse.status_code == 200
    assert reponse.json() == {"email_available": False}


async def test_le_code_recu_par_courriel_change_le_mot_de_passe(client, boite):
    await inscrire(client)

    assert (await client.post(OUBLI, json={"email": "jean@exemple.com"})).json() == {
        "email_available": True
    }
    assert boite[-1]["To"] == "jean@exemple.com"
    code = code_du_courriel(boite)

    reponse = await client.post(
        REINIT, json={"email": "jean@exemple.com", "code": code, "password": "Nouveau22"}
    )
    assert reponse.status_code == 200
    # Le code de secours n'a pas servi : inutile d'en imposer un nouveau.
    assert reponse.json()["recovery_code"] is None
    # Et le code envoyé est mort.
    encore = await client.post(
        REINIT, json={"email": "jean@exemple.com", "code": code, "password": "Encore333"}
    )
    assert encore.status_code == 400


async def test_le_courriel_part_dans_la_langue_de_la_personne(client, boite):
    await inscrire(client)
    await client.post(
        OUBLI, json={"email": "jean@exemple.com"}, headers={"Accept-Language": "es-ES"}
    )

    assert boite[-1]["Subject"] == "Tu código de FightConnect"


async def test_un_compte_inconnu_recoit_la_meme_reponse_et_rien_ne_part(client, boite):
    await inscrire(client)
    connu = await client.post(OUBLI, json={"email": "jean@exemple.com"})
    inconnu = await client.post(OUBLI, json={"email": "personne@exemple.com"})

    assert (connu.status_code, connu.json()) == (inconnu.status_code, inconnu.json())
    assert len(boite) == 1


async def test_un_double_appui_n_envoie_qu_un_code(client, boite):
    await inscrire(client)
    await client.post(OUBLI, json={"email": "jean@exemple.com"})
    await client.post(OUBLI, json={"email": "jean@exemple.com"})

    assert len(boite) == 1


async def test_cinq_envois_par_heure_au_plus(client, boite, monkeypatch):
    monkeypatch.setattr(mot_de_passe, "ENTRE_DEUX_ENVOIS", timedelta(0))
    await inscrire(client)
    for _ in range(8):
        await client.post(OUBLI, json={"email": "jean@exemple.com"})

    assert len(boite) == mot_de_passe.ENVOIS_MAX


async def test_un_code_perime_ne_vaut_plus_rien(client, boite, database):
    await inscrire(client)
    await client.post(OUBLI, json={"email": "jean@exemple.com"})
    await database.password_resets.update_one(
        {}, {"$set": {"expires_at": datetime.now(timezone.utc) - timedelta(seconds=1)}}
    )

    reponse = await client.post(
        REINIT,
        json={
            "email": "jean@exemple.com",
            "code": code_du_courriel(boite),
            "password": "Nouveau22",
        },
    )
    assert reponse.status_code == 400


async def test_deviner_le_code_verrouille_comme_la_connexion(client):
    corps = await inscrire(client)
    for _ in range(8):
        faux = await client.post(
            REINIT, json={"email": "jean@exemple.com", "code": "000000", "password": "Nouveau22"}
        )
        assert faux.status_code == 400

    # Même le bon code attend : sinon le verrou ne protégerait rien.
    bon = await client.post(
        REINIT,
        json={
            "email": "jean@exemple.com",
            "code": corps["recovery_code"],
            "password": "Nouveau22",
        },
    )
    assert bon.status_code == 429


async def test_un_courriel_qui_ne_part_pas_ne_laisse_pas_de_code(client, database, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "smtp_user", "app@exemple.com")
    monkeypatch.setattr(settings, "smtp_password", "secret")

    def en_panne(_):
        raise OSError("boîte injoignable")

    monkeypatch.setattr(courriel, "_remettre", en_panne)
    await inscrire(client)

    assert (await client.post(OUBLI, json={"email": "jean@exemple.com"})).status_code == 200
    assert await database.password_resets.count_documents({}) == 0


async def test_un_nouveau_code_de_secours_exige_le_mot_de_passe(client):
    session = await register(client)

    faux = await client.post(
        "/api/v1/auth/recovery-code", json={"password": "Mauvais99"}, headers=session["headers"]
    )
    # 403 : un 401 fermerait la session du mobile pour une faute de frappe.
    assert faux.status_code == 403

    bon = await client.post(
        "/api/v1/auth/recovery-code", json={"password": "Sparring1"}, headers=session["headers"]
    )
    assert bon.status_code == 200
    reponse = await client.post(
        REINIT,
        json={
            "email": "jean@exemple.com",
            "code": bon.json()["recovery_code"],
            "password": "Nouveau22",
        },
    )
    assert reponse.status_code == 200


async def test_deux_inscriptions_simultanees_donnent_un_email_pris(client, database, monkeypatch):
    async def doublon(_):
        raise DuplicateKeyError("email")

    monkeypatch.setattr(type(database.users), "insert_one", lambda self, doc: doublon(doc))
    reponse = await client.post(
        "/api/v1/auth/signup",
        json={
            "email": "deux@exemple.com",
            "password": "Sparring1",
            "first_name": "Jean",
            "last_name": "Dupont",
            "discharge_accepted": True,
        },
    )
    assert reponse.status_code == 409


async def test_une_base_injoignable_se_dit_clairement():
    class Panne:
        def __getattr__(self, _):
            return self

        async def find_one(self, *_, **__):
            raise ServerSelectionTimeoutError("localhost:27017 refusé")

    app = create_app()
    app.dependency_overrides[get_database] = Panne
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        reponse = await http.post(
            "/api/v1/auth/login", json={"email": "jean@exemple.com", "password": "Sparring1"}
        )

    assert reponse.status_code == 503
    assert "pas accessibles" in reponse.json()["detail"]
    # Rien de l'installation ne doit fuiter.
    assert "27017" not in reponse.text


async def test_supprimer_son_compte_efface_aussi_les_demandes_de_code(client, database, boite):
    session = await register(client)
    await client.post(OUBLI, json={"email": "jean@exemple.com"})
    assert await database.password_resets.count_documents({}) == 1

    await client.request(
        "DELETE", "/api/v1/auth/me", json={"password": "Sparring1"}, headers=session["headers"]
    )
    assert await database.password_resets.count_documents({}) == 0
