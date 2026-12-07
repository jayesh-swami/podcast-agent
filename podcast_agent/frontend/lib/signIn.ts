// The sign-in page, with the page to come back to: /login?next=/episodes/42
export function signInUrl() {
  const page = window.location.pathname;
  return page === "/" ? "/login" : `/login?next=${page}`;
}

// Where to go after signing in. Only to pages of ours: anyone can make a link to our
// sign-in page with another site in `next`.
export function pageAfterSignIn() {
  const next = new URLSearchParams(window.location.search).get("next") ?? "";
  return /^\/(briefings|episodes)\/\d+$/.test(next) ? next : "/";
}
