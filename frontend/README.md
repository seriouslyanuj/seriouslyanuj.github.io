# Portfolio Frontend

React + Vite + TypeScript + Tailwind CSS + Framer Motion

## Tech Stack

- **React 18** – UI library
- **Vite** – Build tool and development server
- **TypeScript** – Type safety
- **Tailwind CSS** – Utility-first CSS
- **Framer Motion** – Animations
- **Web3Forms** – Contact form email delivery via HTTPS
- **Axios** – Optional HTTP client for future FastAPI integrations

## Project Structure

```
frontend/
├── public/                  # Static assets
├── src/
│   ├── components/          # React components
│   │   ├── Navbar.tsx
│   │   ├── Hero.tsx
│   │   ├── ProfessionalSummary.tsx
│   │   ├── Experience.tsx
│   │   ├── Projects.tsx
│   │   ├── TechnicalSkills.tsx
│   │   ├── Achievements.tsx
│   │   ├── ArchitecturePhilosophy.tsx
│   │   ├── Contact.tsx
│   │   └── Footer.tsx
│   ├── lib/
│   │   └── api.ts           # Web3Forms contact integration and optional API client
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── .env.example
├── index.html
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
└── package.json
```

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

```bash
cd frontend
npm install
```

### Environment Variables

Copy `.env.example` to `.env` and set the Web3Forms access key issued for your verified email:

```dotenv
VITE_WEB3FORMS_ACCESS_KEY=your_access_key
VITE_API_BASE_URL=http://localhost:8080
```

The backend URL is optional for future FastAPI integrations. The contact form does not require FastAPI, SMTP, or a database. Web3Forms access keys are intended for browser use; never put unrelated secrets in Vite environment variables.

### Development

```bash
npm run dev
```

Visit http://localhost:3000/

### Build for Production

```bash
npm run build
```

The output is in `dist/`. The GitHub Pages workflow reads the repository Actions variable `VITE_WEB3FORMS_ACCESS_KEY` at build time. The live site is https://seriouslyanuj.github.io/.

## Contact Form

`Contact.tsx` submits through `sendContactMessage` in `src/lib/api.ts`, which sends the visitors’ name, email, and message to Web3Forms for delivery to the configured inbox. The existing honeypot and success/error states are retained. Set up additional spam protection in Web3Forms if needed.

FastAPI remains available for future integrations; see `../backend/README.md` for its separate configuration.
