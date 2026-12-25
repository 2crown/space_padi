# Authentication flow

Space Padi uses Auth.js (NextAuth) for Google OAuth and FastAPI for account
registration, email/password login, and application API tokens. The browser
uses the application access token for FastAPI requests, regardless of which
sign-in method was used.

## Email and password

1. The login form validates the email and password, then sends JSON credentials
   to `POST /api/auth/login` on the FastAPI server.
2. FastAPI verifies the password and returns an application response containing
   an `access_token`, `token_type`, and user information.
3. The frontend stores the access token in local storage and Redux, sets the
   `space-padi-authenticated=1` cookie, and navigates to `/dashboard`.
4. The Next.js proxy allows dashboard routes when this cookie is present.
   FastAPI endpoints still authenticate the application token; the marker
   cookie is only used for frontend route gating.

Registration follows the same token flow. `POST /api/users` creates the
account, assigns the default `user` role, and returns a login response.

## Google sign-in

1. The Google button starts Auth.js sign-in and requests a return to
   `/dashboard`.
2. Auth.js handles the Google OAuth callback at
   `/api/auth/callback/google`.
3. In the Auth.js JWT callback, the frontend sends Google's `id_token` to
   `POST /api/auth/google` on FastAPI.
4. FastAPI verifies the token's audience against `AUTH_GOOGLE_ID` and requires
   a verified email. It links the matching account or creates a new account
   with the default `user` role, then returns an application access token.
5. Auth.js stores that access token in its encrypted session. The
   `AuthSessionBridge` copies it to local storage and Redux and sets the
   `space-padi-authenticated=1` cookie. The Auth.js session itself also
   authorizes dashboard navigation.

## FastAPI requests and token validation

RTK Query sends requests to `NEXT_PUBLIC_FASTAPI_BASE_URL`. When an application
access token is available, the frontend sends it in the header:

```http
Authorization: Bearer <access_token>
```

FastAPI's `get_current_user` accepts either an application bearer token or an
Auth.js session cookie. Bearer tokens are signed by the API, expire after 30
days, and include a token ID used to reject tokens invalidated by a later
sign-in. For API request details and role behavior, see
[Authentication](./authentication.md).

The Next.js proxy in `frontend/src/proxy.ts` protects `/dashboard/:path*`.
Unauthorized requests are directed to `/login`. The
`space-padi-authenticated` cookie is a client-side route-gating marker, not an
API credential; protected FastAPI endpoints validate the bearer token or
Auth.js cookie independently.

## Environment configuration

Set these in the frontend environment (for example, `frontend/.env.local`):

```dotenv
NEXT_PUBLIC_FASTAPI_BASE_URL=http://localhost:8000
AUTH_GOOGLE_ID=<Google OAuth client ID>
AUTH_GOOGLE_SECRET=<Google OAuth client secret>
AUTH_SECRET=<shared Auth.js secret>
NEXTAUTH_URL=http://localhost:3000
```

Set these in the FastAPI environment:

```dotenv
AUTH_GOOGLE_ID=<same Google OAuth client ID>
NEXT_AUTH_SECRET=<same value as frontend AUTH_SECRET>
NEXTAUTH_URL=http://localhost:3000
CLIENT_URL=http://localhost:3000
JWT_SECRET=<optional API token signing secret>
```

`NEXT_AUTH_SECRET` must match the frontend `AUTH_SECRET` so FastAPI can decrypt
Auth.js session cookies. The API also recognizes `NEXTAUTH_SECRET` and
`AUTH_SECRET` as fallbacks. If `JWT_SECRET` is set, it signs application
bearer tokens independently; otherwise the API uses its NextAuth secret.
`CLIENT_URL` must be the frontend origin allowed by FastAPI CORS.

Add the following redirect URI to the Google OAuth client for local
development:

```text
http://localhost:3000/api/auth/callback/google
```

Use the corresponding HTTPS frontend origin and callback URI in production.
Keep secrets private and do not commit populated environment files.
