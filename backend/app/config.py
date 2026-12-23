"""Configuration de l'application, lue depuis l'environnement."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_JWT_SECRET = "changez-moi-en-production"
DEFAULT_MONGODB_URI = "mongodb://localhost:27017"
MIN_JWT_SECRET_BYTES = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # --- Base de données ---
    mongodb_uri: str = DEFAULT_MONGODB_URI
    mongodb_db: str = "fightconnect"

    # Railway injecte `MONGO_URL` dès que sa base MongoDB est ajoutée au projet.
    # L'accepter évite d'avoir à ouvrir un compte MongoDB Atlas séparé : la base
    # vit dans le même projet que l'API et sa chaîne de connexion est renseignée
    # toute seule.
    mongo_url: str = ""

    # --- Environnement ---
    # « production » active les garde-fous : secret JWT par défaut refusé,
    # origines CORS explicites exigées.
    environment: str = "development"

    # --- Authentification ---
    # Doit impérativement être surchargée en production : la valeur par défaut
    # permet seulement de démarrer en local.
    jwt_secret: str = DEFAULT_JWT_SECRET
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 30  # 30 jours

    # Comptes administrateurs, par e-mail, séparés par des virgules. Le droit
    # admin vit ici, dans la configuration du serveur, et non en base : un compte
    # dont on prendrait le contrôle ne peut donc pas se promouvoir lui-même en
    # écrivant dans son propre document.
    admin_emails: str = ""

    # --- Stripe ---
    stripe_secret_key: str = ""
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""
    currency: str = "eur"

    # Jeton de la fenêtre de surveillance. Vide — c'est la valeur par défaut —
    # les routes d'administration n'existent tout simplement pas : mieux vaut
    # une fonctionnalité absente qu'une porte ouverte parce qu'on a oublié de
    # définir une variable.
    admin_token: str = ""

    # Jeton distinct pour les rares actions qui écrivent. Lire et agir ne se
    # donnent pas ensemble : le premier peut vivre dans la configuration d'un
    # assistant, le second ne le doit pas.
    admin_write_token: str = ""

    # --- Modération IA ---
    openai_api_key: str = ""
    openai_moderation_model: str = "omni-moderation-latest"

    # --- Adresse publique ---
    # Utilisée comme point de retour après l'inscription Stripe. Vide, l'adresse
    # est déduite de la requête, ce qui suffit dans la plupart des cas.
    public_base_url: str = ""

    # --- Contact ---
    # Adresse affichée sur les pages publiques (confidentialité, suppression du
    # compte). Le Play Store exige un moyen de contact ; vide, les pages
    # renvoient vers la messagerie de l'application.
    contact_email: str = ""

    # --- Courriels ---
    # Un seul usage : le code de « mot de passe oublié ». N'importe quelle boîte
    # convient ; pour Gmail, une adresse et un « mot de passe d'application »
    # suffisent, les deux premières valeurs sont déjà les bonnes. Vide, le code
    # de secours remis à l'inscription reste le moyen de revenir.
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_password: str = ""
    # Adresse d'expédition, si elle diffère de `smtp_user`.
    mail_from: str = ""

    # --- Application web ---
    # Dossier contenant l'export web du mobile. Servi par cette même API quand il
    # est présent : un seul déploiement suffit alors pour l'API et l'application.
    web_dir: str = "webapp"

    # --- Aviso legal (loi espagnole LSSI, article 10) ---
    # Tout site ou application qui propose un service en Espagne doit afficher
    # qui en est responsable : nom, NIF ou NIE, adresse et email. Ces données
    # sont personnelles : elles vivent dans l'environnement de l'hébergeur,
    # jamais dans le dépôt. En production, l'API refuse de démarrer sans elles.
    legal_titular: str = ""
    legal_nif: str = ""
    legal_domicilio: str = ""

    # --- Divers ---
    cors_origins: str = "*"
    # Part de la plateforme, prélevée sur le versement au partenaire. Elle ne
    # s'ajoute pas au total : celui qui réserve paie le tarif annoncé.
    # `frontend/constants/config.ts` reprend cette valeur pour afficher le
    # décompte avant la création de la demande ; un test de cohérence échoue si
    # les deux divergent.
    commission_rate: float = 0.15

    @property
    def database_uri(self) -> str:
        """Chaîne de connexion effective.

        `MONGODB_URI` l'emporte quand elle est renseignée explicitement ; sinon on
        se rabat sur le `MONGO_URL` de l'hébergeur, puis sur le serveur local.
        """
        if self.mongodb_uri != DEFAULT_MONGODB_URI:
            return self.mongodb_uri
        return self.mongo_url or self.mongodb_uri

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod"}

    @property
    def admin_email_list(self) -> list[str]:
        return [e.strip().lower() for e in self.admin_emails.split(",") if e.strip()]

    def is_admin_email(self, email: str | None) -> bool:
        """Vrai si cet e-mail figure dans la liste des administrateurs."""
        return bool(email) and email.strip().lower() in self.admin_email_list

    @property
    def is_stripe_configured(self) -> bool:
        return self.stripe_secret_key.startswith("sk_")

    @property
    def is_openai_configured(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def is_mail_configured(self) -> bool:
        return bool(self.smtp_host and self.smtp_user.strip() and self.smtp_password.strip())

    @property
    def legal_notice_missing(self) -> list[str]:
        """Variables de l'aviso legal encore vides, dans l'ordre de la page."""
        champs = {
            "LEGAL_TITULAR": self.legal_titular,
            "LEGAL_NIF": self.legal_nif,
            "LEGAL_DOMICILIO": self.legal_domicilio,
        }
        return [nom for nom, valeur in champs.items() if not valeur.strip()]

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def allows_any_origin(self) -> bool:
        return "*" in self.cors_origin_list

    def check_production_safety(self) -> None:
        """Refuse de démarrer en production avec une configuration dangereuse.

        Un secret JWT laissé à sa valeur par défaut permettrait à n'importe qui
        de forger un jeton valide : mieux vaut un démarrage qui échoue bruyamment
        qu'une API ouverte qui a l'air de fonctionner.
        """
        if not self.is_production:
            return
        if self.jwt_secret == DEFAULT_JWT_SECRET:
            raise RuntimeError(
                "JWT_SECRET est resté à sa valeur par défaut. "
                "Générez-en un : python -c \"import secrets; print(secrets.token_urlsafe(48))\""
            )
        # HS256 signe avec une clé de 256 bits : une clé plus courte se devine
        # plus vite que l'algorithme ne le laisse croire (RFC 7518, § 3.2).
        if len(self.jwt_secret.encode()) < MIN_JWT_SECRET_BYTES:
            raise RuntimeError(
                f"JWT_SECRET est trop court : {MIN_JWT_SECRET_BYTES} octets minimum. "
                "Générez-en un : python -c \"import secrets; print(secrets.token_urlsafe(48))\""
            )
        # Une page d'aviso legal à trous serait pire qu'une erreur : elle
        # aurait l'air conforme sans l'être. Mieux vaut ne pas démarrer.
        manquants = self.legal_notice_missing
        if manquants:
            raise RuntimeError(
                "L'aviso legal exigé en Espagne (LSSI, art. 10) est incomplet : "
                f"renseignez {', '.join(manquants)} dans l'environnement de l'hébergeur."
            )


@lru_cache
def get_settings() -> Settings:
    """Instance unique : la configuration est relue une seule fois par process."""
    return Settings()
