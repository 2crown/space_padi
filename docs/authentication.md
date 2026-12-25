# Authentication

The API accepts either an application Bearer token or an Auth.js/NextAuth
encrypted session cookie on endpoints that use `get_current_user`.

Configure `NEXT_AUTH_SECRET` to the same secret as the frontend's `AUTH_SECRET`;
the API uses it to read Auth.js session cookies. The app requires a NextAuth
secret at startup.
`NEXTAUTH_SECRET` and `AUTH_SECRET` are also recognized. The application JWT
uses `JWT_SECRET` when set; otherwise it uses the NextAuth secret. Application
JWTs currently expire after 30 days. Set `NEXTAUTH_URL` to the public
NextAuth URL so the API expects the correct secure or non-secure session cookie
name.

For Google sign-in, configure `AUTH_GOOGLE_ID` on the API to the same Google
OAuth client ID used by the frontend. Configure FastAPI's `CLIENT_URL` to the
frontend origin so browser login requests pass CORS checks. The Google login
endpoint verifies the ID token and requires a verified email address.

Create an API token with `POST /api/auth/token`, sending an
`application/x-www-form-urlencoded` body with `username` (the account email)
and `password`. The response contains an `access_token` and `token_type`.
Alternatively, log in with `POST /api/auth/login` using a JSON body containing
`email` and `password`; it returns the same token response.
Send it on protected requests as `Authorization: Bearer <access_token>`.
`GET /api/auth/me` returns the authenticated account and accepts either this
Bearer token or the NextAuth session cookie.

Application access tokens include a `roles` array containing the role names
assigned through the `role_users` join table. The role list reflects the user's
assignments when the token is issued; obtain a new token after changing roles.
New accounts are automatically assigned the `user` role. Existing accounts can
be assigned a role by an administrator with
`PUT /api/roles/{role_id}/users/{user_id}`. This endpoint requires an authenticated
account already assigned the `admin` role and returns 404 if the user or role
does not exist. To bootstrap the first administrator, assign the `admin` role to
an account through a controlled database operation; role-management mutations
are restricted to administrators.

NextAuth cookie-authenticated requests using POST, PUT, PATCH, or DELETE must
also include the CSRF cookie and matching `X-XSRF-Token` header unless
`ENV=dev`.

Existing accounts whose passwords were stored as plaintext are upgraded to a
bcrypt-based hash on their first successful token request.
