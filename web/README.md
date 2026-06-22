# LYRA — Front web (React + Vite + PWA)

Front responsive (mobile-first) de LYRA, consommant l'API FastAPI (`../api`).

## Prérequis
- Node.js ≥ 18 (testé avec Node 24)
- L'API backend lancée : depuis la racine du repo, `uvicorn api.main:app --reload` (http://localhost:8000)

## Développement
```bash
cd web
npm install
npm run dev
```
Front sur http://localhost:5173 (le CORS de l'API autorise déjà cette origine).

## Build de production
```bash
npm run build      # tsc -b && vite build  ->  dist/
npm run preview    # sert le build
```

## Configuration
- `VITE_API_URL` (optionnel) : URL de base de l'API. Défaut `http://localhost:8000`.
  Créer un `.env` : `VITE_API_URL=https://mon-serveur`.

## PWA
Le `vite-plugin-pwa` génère manifest + service worker (installable, base offline).
⚠️ Ajouter les icônes `public/pwa-192x192.png` et `public/pwa-512x512.png` (référencées
dans le manifest) pour une installation propre sur mobile.

## Stack
- React 18 + TypeScript + Vite 6
- Tailwind CSS v4 (`@tailwindcss/vite`)
- vite-plugin-pwa
- Thème sombre repris de l'app desktop (#1E1E1E / #4CAF50 / #F44336)
