const AUTH_COOKIE_NAME = "space-padi-authenticated";

export function setAuthenticatedCookie() {
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${AUTH_COOKIE_NAME}=1; Path=/; SameSite=Lax${secure}`;
}

export function clearAuthenticatedCookie() {
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${AUTH_COOKIE_NAME}=; Path=/; Max-Age=0; SameSite=Lax${secure}`;
}
