# ArogyaRakshak Web Client (`apps/web`)

The patient-facing web frontend for **ArogyaRakshak**, built with **Next.js 16 App Router**, **React 19**, and **TypeScript**. The interface is available in English, Hindi and Marathi (Hindi and Marathi are machine translated and unreviewed), and case progress arrives over Server-Sent Events.

---

## Features
- **Languages**: English, Hindi and Marathi interface (`docs/localization.md`).
- **Document Ingestion Interface**: Drag-and-drop file upload for hospital bills, prescriptions, and claim denial letters.
- **Progress Streaming**: Subscribes to the case's SSE stream to show auditing steps as they happen.
- **Responsive Layout**: Designed for mobile and desktop screens.

---

## Directory Layout
```text
apps/web/
├── app/
│   ├── globals.css          # Design tokens, typography, and styling variables
│   ├── layout.tsx           # Root layout with HTML metadata & header
│   └── page.tsx             # Interactive dashboard and intake portal
├── Dockerfile               # Node.js container definition
├── package.json             # Dependencies and scripts
└── tsconfig.json            # TypeScript configuration
```

---

## Getting Started

### Prerequisites
- Node.js 20 (the version the web container and CI build with)
- npm (or yarn / pnpm)

### Development
```bash
# 1. Install dependencies
npm install

# 2. Run local dev server
npm run dev
```

Open [http://localhost:47100](http://localhost:47100). Public pages: `/` and `/help` (help, privacy,
limits and about; the old `/platform`, `/how-it-works`, `/security` and `/about` redirect). Account pages: `/login`, `/register`, `/verify`, `/forgot-password`,
`/reset-password`. The workspace under `/app` requires sign-in: `/app` (My cases: the account's cases, then the five papers with the upload box), `/app/case`,
`/app/case/<module>`, `/app/case/reports`, `/app/settings`. `/review` is the clinical reviewer
workspace (`/clinical-review` redirects there). Development-only galleries (`next dev`):
`/motion-lab`, `/primitives`.

### Building for Production
```bash
npm run build
npm run start
```

### Linting
```bash
npm run lint
```
