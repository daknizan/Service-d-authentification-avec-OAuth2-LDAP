# Microservice d'authentification Django OAuth2 + LDAP

Ce projet fournit une base professionnelle pour un microservice indépendant chargé de l'authentification OAuth2, de l'intégration LDAP et de l'autorisation par rôles.

## Architecture générale

```mermaid
flowchart LR
    Client["Client web/mobile/service"] -->|"OAuth2 authorization code, PKCE ou password trusted"| Auth["Auth Service Django"]
    Auth -->|"bind/search utilisateur"| LDAP["LDAP existant"]
    Auth -->|"stockage users locaux, tokens, rôles, audit"| DB["PostgreSQL"]
    API["Microservices métier"] -->|"Bearer token"| Auth
    API -->|"introspection ou validation locale selon stratégie"| Auth
```

Le service conserve une copie locale minimale des utilisateurs LDAP pour associer tokens, rôles applicatifs et journaux d'audit. LDAP reste la source d'identité et de groupes.

## Structure du projet

```text
auth_service/        Configuration Django, OAuth2, LDAP, sécurité et URLs
accounts/            Utilisateur local miroir LDAP, endpoint /me
authorization/       Rôles applicatifs et mapping groupes LDAP -> rôles
audit/               Journalisation applicative et endpoint audit
Dockerfile           Image de production
docker-compose.yml   API + PostgreSQL
requirements.txt     Dépendances Python
.env.example         Variables d'environnement attendues
```

## Schéma OAuth2 + LDAP

1. Le client demande un token à `/oauth/token/`.
2. Django OAuth Toolkit délègue l'authentification utilisateur à Django.
3. `django-auth-ldap` vérifie le couple identifiant/mot de passe auprès du LDAP.
4. Les attributs LDAP alimentent le modèle `accounts.User`.
5. Les groupes LDAP sont synchronisés vers les groupes Django.
6. `authorization.services.sync_roles_from_ldap_groups` applique les mappings LDAP -> rôles.
7. Django OAuth Toolkit génère un access token et éventuellement un refresh token.
8. Les APIs protégées utilisent `Authorization: Bearer <token>`.
9. Les microservices métier valident le token via introspection ou en appelant ce service.

## Modèles

- `accounts.User` : utilisateur local miroir du compte LDAP.
- `authorization.Role` : rôle applicatif stable, par exemple `security_admin`, `auditor`, `billing_reader`.
- `authorization.LdapGroupRoleMapping` : association entre un groupe LDAP et un rôle applicatif.
- `authorization.UserRole` : rôles actifs attribués à l'utilisateur, avec source `ldap`.
- `audit.AuditEvent` : trace des accès API/OAuth2.

## Endpoints principaux

| Méthode | Endpoint | Rôle |
| --- | --- | --- |
| POST | `/oauth/token/` | Générer un access token OAuth2 |
| POST | `/oauth/revoke/` | Révoquer un token |
| POST | `/oauth/introspect/` | Introspecter un token |
| GET | `/api/v1/auth/me/` | Profil, groupes et rôles de l'utilisateur courant |
| GET | `/api/v1/users/` | Consultation IAM réservée aux admins |
| GET | `/api/v1/roles/` | Consultation des rôles et mappings |
| GET | `/api/v1/audit-events/` | Consultation des logs d'audit |

## Configuration OAuth2

La configuration est dans `auth_service/settings.py` :

- `ACCESS_TOKEN_EXPIRE_SECONDS=900` : token court, 15 minutes.
- `REFRESH_TOKEN_EXPIRE_SECONDS=86400` : refresh token court, à ajuster.
- `ROTATE_REFRESH_TOKEN=true` : rotation à chaque renouvellement.
- scopes : `read`, `write`, `roles`, `introspect`, `admin`.

Flux recommandés :

- Web/mobile : Authorization Code + PKCE.
- Service à service : Client Credentials.
- Legacy interne uniquement : Password Grant avec LDAP, seulement pour clients hautement fiables.

## Configuration LDAP

Variables importantes :

```env
LDAP_SERVER_URI=ldaps://ldap.example.com:636
LDAP_BIND_DN=cn=readonly,dc=example,dc=com
LDAP_BIND_PASSWORD=change-me
LDAP_USER_SEARCH_BASE=ou=users,dc=example,dc=com
LDAP_USER_SEARCH_FILTER=(uid=%(user)s)
LDAP_GROUP_SEARCH_BASE=ou=groups,dc=example,dc=com
LDAP_REQUIRE_GROUP=cn=app-users,ou=groups,dc=example,dc=com
```

Le service utilise LDAPS, un compte bind en lecture seule et `AUTH_LDAP_MIRROR_GROUPS=True` pour synchroniser les groupes LDAP côté Django.

## Permissions par rôle

Les vues DRF combinent trois niveaux :

1. Authentification : `OAuth2Authentication`.
2. Scope OAuth2 : `TokenHasScope`.
3. Rôle applicatif : `HasRole`.

Exemple :

```python
class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated, TokenHasScope, HasRole]
    required_scopes = ["roles"]
    required_roles = ["security_admin", "iam_admin"]
```

## Démarrage local

```bash
cp .env.example .env
docker compose up --build
```

Initialiser les rôles d'exemple :

```bash
docker compose exec auth-api python manage.py bootstrap_roles
```

Créer ensuite une application OAuth2 dans l'admin Django. Pour un client backend confidentiel, utiliser `Confidential` et le grant adapté (`authorization-code`, `client-credentials` ou `password` uniquement pour legacy interne contrôlé).

## Scénario complet

1. L'utilisateur `jdupont` soumet ses identifiants au client.
2. Le client appelle `/oauth/token/` avec son `client_id`, son secret si applicable, le grant type et les scopes demandés.
3. Django OAuth Toolkit appelle `authenticate`.
4. `django-auth-ldap` effectue un bind LDAP avec `jdupont`.
5. LDAP retourne les attributs utilisateur et ses groupes.
6. Django met à jour `accounts.User`.
7. Les groupes LDAP sont synchronisés.
8. Les mappings `LdapGroupRoleMapping` activent les `UserRole` correspondants.
9. Un access token court est émis.
10. Le client appelle `/api/v1/auth/me/` avec `Authorization: Bearer ...`.
11. DRF valide le token, vérifie le scope `read`, puis retourne profil, groupes et rôles.
12. Un microservice métier reçoit le même token et l'introspecte auprès de `/oauth/introspect/`.

## Sécurité production

- Forcer HTTPS et HSTS derrière un reverse proxy.
- Utiliser LDAPS avec validation stricte du certificat LDAP.
- Stocker secrets et mots de passe dans un vault, pas dans Git.
- Access tokens courts et refresh tokens rotatifs.
- Révoquer les tokens lors du départ utilisateur ou de changement critique de rôle.
- Journaliser les accès OAuth2 et API sans enregistrer les mots de passe ni les tokens.
- Restreindre `/oauth/introspect/` aux clients backend autorisés.
- Séparer clients OAuth2 publics, confidentiels et service-to-service.
- Appliquer rate limiting au token endpoint via reverse proxy ou middleware dédié.
- Activer sauvegardes PostgreSQL, chiffrement disque et supervision.
- Exécuter le conteneur en utilisateur non-root.

## Tests à prévoir

- Authentification LDAP réussie et échouée.
- Synchronisation attributs utilisateur.
- Mapping groupe LDAP vers rôle.
- Désactivation d'un rôle quand l'utilisateur quitte un groupe LDAP.
- Génération, expiration, révocation et refresh des tokens.
- Vérification des scopes OAuth2.
- Vérification des rôles sur chaque endpoint sensible.
- Audit log créé pour accès API et OAuth2.
- Tests d'intégration avec un LDAP de test ou un mock LDAP.
