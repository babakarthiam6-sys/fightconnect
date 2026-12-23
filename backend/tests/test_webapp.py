"""L'application web servie par l'API ne doit masquer aucune route de l'API."""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.database import get_database
from app.main import create_app


@pytest_asyncio.fixture
async def client_avec_web(database, tmp_path, monkeypatch):
    """Une API démarrée avec un export web factice monté à la racine."""
    (tmp_path / "index.html").write_text("<html>application</html>", encoding="utf-8")
    (tmp_path / "_expo").mkdir()
    (tmp_path / "_expo" / "bundle.js").write_text("// bundle", encoding="utf-8")

    from app.config import get_settings

    get_settings.cache_clear()
    monkeypatch.setenv("WEB_DIR", str(tmp_path))

    app = create_app()
    app.dependency_overrides[get_database] = lambda: database

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        yield http

    get_settings.cache_clear()


async def test_la_racine_sert_l_application(client_avec_web):
    response = await client_avec_web.get("/")

    assert response.status_code == 200
    assert "application" in response.text


async def test_les_fichiers_du_bundle_sont_servis(client_avec_web):
    assert (await client_avec_web.get("/_expo/bundle.js")).status_code == 200


async def test_un_chemin_inconnu_retombe_sur_l_application(client_avec_web):
    """Le routage se fait dans le navigateur : /partner/abc doit rendre la page."""
    response = await client_avec_web.get("/partner/abc")

    assert response.status_code == 200
    assert "application" in response.text


async def test_le_manifeste_porte_son_type(client_avec_web, tmp_path):
    """Sans type déclaré, le navigateur reçoit du texte brut."""
    (tmp_path / "manifest.webmanifest").write_text("{}", encoding="utf-8")

    response = await client_avec_web.get("/manifest.webmanifest")

    assert response.headers["content-type"].startswith("application/manifest+json")


async def test_la_page_est_toujours_revalidee(client_avec_web):
    """Une page gardée en cache appellerait un paquet que le déploiement suivant
    a remplacé : écran blanc chez ceux qui ont installé l'application."""
    for chemin in ("/", "/index.html", "/partner/abc"):
        response = await client_avec_web.get(chemin)
        assert response.headers["cache-control"] == "no-cache", chemin


async def test_les_fichiers_empreintes_restent_en_cache(client_avec_web, tmp_path):
    """Leur nom change avec leur contenu : les redemander serait du temps perdu."""
    dossier = tmp_path / "_expo" / "static" / "js"
    dossier.mkdir(parents=True)
    (dossier / "entry-abc.js").write_text("// paquet", encoding="utf-8")

    present = await client_avec_web.get("/_expo/static/js/entry-abc.js")
    absent = await client_avec_web.get("/_expo/static/js/entry-ancien.js")

    assert "immutable" in present.headers["cache-control"]
    # Un paquet disparu ne doit pas revenir déguisé en page web : le navigateur
    # l'exécuterait comme du JavaScript, et le garderait un an.
    assert absent.status_code == 404


async def test_l_api_reste_prioritaire_sur_le_montage(client_avec_web):
    """Le piège : un montage placé trop tôt masquerait toute l'API."""
    sante = await client_avec_web.get("/health")
    assert sante.status_code == 200
    assert sante.json()["web_app"] is True

    # Une route d'API protégée doit répondre 401, et non servir l'application
    # web : c'est le signe que le montage n'a pas avalé /api.
    assert (await client_avec_web.get("/api/v1/partners")).status_code == 401
    assert (await client_avec_web.get("/api/v1/auth/me")).status_code == 401


async def test_la_documentation_reste_accessible(client_avec_web):
    assert (await client_avec_web.get("/docs")).status_code == 200


@pytest.mark.asyncio
async def test_les_pages_legales_repondent_sans_authentification(client):
    """Google exige que la page de suppression soit atteignable sans installer
    l'application : quelqu'un qui a désinstallé doit pouvoir effacer ses
    données. Une page derrière un jeton ne vaudrait rien."""
    for chemin in ("/confidentialite", "/suppression", "/aviso-legal"):
        response = await client.get(chemin)

        assert response.status_code == 200, chemin
        assert "text/html" in response.headers["content-type"]
        assert "FightConnect" in response.text
        # La LSSI veut l'aviso legal atteignable depuis chaque page.
        assert 'href="/aviso-legal"' in response.text, chemin


@pytest.mark.asyncio
async def test_la_page_de_confidentialite_dit_l_essentiel(client):
    """Les deux magasins lisent cette page. Trois affirmations doivent y être :
    ce qu'on ne voit pas, comment effacer, et qui d'autre a accès."""
    texte = (await client.get("/confidentialite")).text

    assert "Stripe" in texte
    assert "Supprimer mon compte" in texte
    assert "ne vendons aucune donnée" in texte


def test_l_aviso_legal_affiche_qui_repond_du_service():
    """LSSI, art. 10 : nom, NIF, adresse et email, lisibles par tous."""
    from app.legal import aviso_legal

    page = aviso_legal("Jean Dupont", "X0000000T", "Calle Mayor 1, 03520 Polop")

    assert "Jean Dupont" in page
    assert "X0000000T" in page
    assert "Calle Mayor 1, 03520 Polop" in page
    assert "mailto:" in page
    assert "pendiente" not in page


def test_l_aviso_legal_signale_ce_qui_manque_et_echappe_le_reste():
    """Une donnée absente se voit sur la page au lieu de laisser un blanc ; une
    valeur venue de l'environnement ne peut pas injecter de HTML."""
    from app.legal import aviso_legal

    page = aviso_legal("<script>alert(1)</script>", "", "")

    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
    assert "LEGAL_NIF" in page
    assert "LEGAL_DOMICILIO" in page


@pytest.mark.parametrize("chemin", ["/confidentialite", "/suppression", "/suppression-compte", "/aviso-legal"])
async def test_les_pages_publiques_passent_avant_l_application(client_avec_web, chemin):
    """Le Play Store lit ces pages sans compte : le montage ne doit pas les masquer."""
    response = await client_avec_web.get(chemin)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert response.text != "<html>application</html>"
    assert "FightConnect" in response.text
