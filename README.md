# 1xBet Coupon Finder — version 2

Interface web en français + API FastAPI. Cette version fournit l'interface, la validation des numéros et un adaptateur serveur prêt à être relié à un fournisseur autorisé.

## Démarrer en local

```bash
python -m venv .venv
source .venv/bin/activate       # Windows : .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Ouvrir http://127.0.0.1:8000

## État réel de l'intégration

- Le bouton « Accéder à 1xBet » ouvre le site officiel dans un nouvel onglet.
- Le site ne collecte aucun identifiant ni mot de passe.
- Une session ouverte sur le domaine 1xBet n'est pas automatiquement accessible depuis cette application (isolation des domaines et cookies).
- La consultation automatique d'un coupon n'est pas activée tant qu'un fournisseur/API autorisé ne fournit pas un accès documenté.

## Connecter un fournisseur autorisé

Copier `.env.example` vers `.env` ou définir les variables dans l'environnement :

```env
COUPON_PROVIDER_URL=https://api.fournisseur-autorise.example
COUPON_PROVIDER_KEY=votre_cle_api
```

Le code attend une route documentée `GET {COUPON_PROVIDER_URL}/coupons/{coupon_id}` avec un jeton Bearer et une réponse JSON de cette forme :

```json
{
  "coupon_id": "80808545112",
  "status": "Trouvé",
  "message": "Coupon récupéré",
  "events": [
    {
      "home": "Équipe A",
      "away": "Équipe B",
      "competition": "Championnat",
      "date": "2026-12-26",
      "selection": "Victoire équipe A",
      "odds": "1.80"
    }
  ]
}
```

Ce format est un contrat d'intégration proposé, pas une API 1xBet connue ou garantie. Ne pas utiliser de scraping de pages protégées, de contournement CAPTCHA, de cookies copiés depuis un navigateur ou de collecte de mots de passe. Avant toute intégration, vérifier les conditions d'utilisation et obtenir les autorisations nécessaires.

## Déploiement

Déployer l'application sur un hébergeur compatible Python/ASGI, configurer les variables d'environnement côté serveur et activer HTTPS. Ne jamais publier la clé API dans le frontend.
