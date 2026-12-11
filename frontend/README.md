# Space Padi frontend

The frontend is a Next.js App Router application with Tailwind CSS, shadcn/ui, and
Serwist-powered PWA support.

## Development

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

Development startup removes any production-generated service worker, and the
app unregisters a previously installed worker on the next page load. Service
worker registrations are origin-specific, so use the same host consistently
(`localhost` or `127.0.0.1`).

Set `NEXT_PUBLIC_FASTAPI_BASE_URL` to the FastAPI server origin. The local
default is `http://localhost:8000`; copy `.env.example` to `.env.local` to
override it. Configure FastAPI's `DEV_CLIENT_URL` as `http://localhost:3000` so
the browser can make cross-origin requests.

The onboarding UI is available at `/onboarding`. It signs in through
`POST /api/auth/login`, then uses RTK Query with Axios to call the FastAPI
onboarding endpoints. The access token is stored in browser local storage.

Stages save independently and can be revisited with Previous. The final Submit
action marks onboarding complete; student details are shown only when the
financial stage is saved with employment status `student`.

## shadcn/ui

The shadcn configuration is in `components.json`. Add components as needed, for
example:

```bash
npx shadcn@latest add button
```

## PWA

The web app manifest is defined in `src/app/manifest.ts`, and the service worker
is defined in `src/app/sw.ts`. Serwist generates `public/sw.js` during a
production build; the app registers it only in production.

```bash
npm run build
npm run start
```

Service workers require HTTPS in production (localhost is supported for local
testing).
