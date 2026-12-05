# Authentication

The API accepts either an application Bearer token or an Auth.js/NextAuth
encrypted session cookie on endpoints that use `get_current_user`.

Configure `NEXT_AUTH_SECRET` to the same secret used by the NextAuth client.
The app requires a NextAuth secret at startup.
`NEXTAUTH_SECRET` and `AUTH_SECRET` are also recognized. The application JWT
uses `JWT_SECRET` when set; otherwise it uses the NextAuth secret. Application
JWTs currently expire after 30 minutes. Set `NEXTAUTH_URL` to the public
NextAuth URL so the API expects the correct secure or non-secure session cookie
name.

Create an API token with `POST /api/auth/token`, sending an
`application/x-www-form-urlencoded` body with `username` (the account email)
and `password`. The response contains an `access_token` and `token_type`.
Send it on protected requests as `Authorization: Bearer <access_token>`.
`GET /api/auth/me` returns the authenticated account and accepts either this
Bearer token or the NextAuth session cookie.

NextAuth cookie-authenticated requests using POST, PUT, PATCH, or DELETE must
also include the CSRF cookie and matching `X-XSRF-Token` header unless
`ENV=dev`.

Existing accounts whose passwords were stored as plaintext are upgraded to a
bcrypt-based hash on their first successful token request.
