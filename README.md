# Anuj Gupta | Portfolio

[View the portfolio](https://seriouslyanuj.github.io/)

This static site uses React, TypeScript, Vite and Tailwind CSS. The contact form sends messages directly from the browser to Web3Forms.

## Run locally

Use Node.js 20 and npm to match the deployment workflow. From the repository root, run

```sh
cd frontend
npm ci
npm run dev
```

Open [localhost:3000](http://localhost:3000). You can browse the site without a Web3Forms key.

## Configure the contact form

Copy [frontend/.env.example](frontend/.env.example) to `frontend/.env`. Set `VITE_WEB3FORMS_ACCESS_KEY` to the key for your verified Web3Forms inbox, then restart Vite. Without a key, the form directs visitors to the email link when they submit.

Vite embeds `VITE_*` values in the public bundle. Use only values intended for browser access.

## Build and preview

From `frontend/`, run

```sh
npm run build
npm run preview
```

The build checks TypeScript and writes the static site to `frontend/dist/`.

## Deploy to GitHub Pages

Select GitHub Actions as the Pages source. Under **Settings → Secrets and variables → Actions → Variables**, add the repository variable `VITE_WEB3FORMS_ACCESS_KEY`.

The [deployment workflow](.github/workflows/deploy.yml) publishes changes to `frontend/` or the workflow file on pushes to `main`. Run it manually after changing the key to rebuild the site. Vite currently assumes the site is served at the domain root.

## Edit the site

- [App.tsx](frontend/src/App.tsx) controls section order.
- [Components](frontend/src/components/) contain section content and layout.
- [index.css](frontend/src/index.css) defines global styles.
- [api.ts](frontend/src/lib/api.ts) handles Web3Forms submissions.
