# akasaquantlabs-site

The company site at **https://akasaquantlabs.com** (Akasa Quantum Labs · Sensei AI).

One static page: plain HTML and CSS, no JavaScript, no build step, no forms, no
third-party requests. It is served by Cloudflare Pages, project `aql-site`.

```
site/
  index.html     the page
  404.html       not-found page
  styles.css
  img/           logo, favicons, team photos
  _headers       Cloudflare Pages response headers (CSP, HSTS, caching)
  robots.txt
```

## Links to the other hosts

The site only links out; nothing here depends on the app repo.

| Link | Target |
|---|---|
| "See the demo" | `https://demo.akasaquantlabs.com` (Pages project `aql-demo`, built from `transmission-line-optimization`) |
| 404 page → projects | `https://app.akasaquantlabs.com` |

Apex redirect rules (app paths and `/api/*` → `app.`, `www` → apex) live in Cloudflare,
not here.

## Preview locally

```sh
python3 -m http.server -d site 8080   # http://localhost:8080
```

(`_headers` only applies on Cloudflare.)

## Deploy

**Automatic (GitHub Actions, `.github/workflows/deploy.yml`):**

| Event | Result |
|---|---|
| Push to `main` touching `site/` | Checks, deploys to production (`akasaquantlabs.com`), then smoke-tests the live site |
| Pull request | `check` (required to merge); `preview.yml` deploys a preview to `pr-<number>.aql-site.pages.dev` (link in the run summary) |
| Actions → Deploy site → Run workflow | Production deploy of the chosen branch |

`scripts/check_site.py` runs first and blocks the deploy if a required file is missing or a
local link/image points at nothing. Run it yourself with `python3 scripts/check_site.py`.

One-time repo setup:

- variable `CLOUDFLARE_ACCOUNT_ID` (repo level): the Cloudflare account ID (dashboard → Workers & Pages → Account ID).
- secret `CLOUDFLARE_API_TOKEN`: a Cloudflare API token with **Account → Cloudflare Pages →
  Edit** and **no client-IP filter**. Add it as an **environment** secret on both
  `production` and `preview` (Settings → Environments), **never as a repo secret**: every
  workflow on every branch can read repo secrets, and anyone with write access can push a
  branch. Both environments only accept `main`, and the preview runs `preview.yml` as it is
  on `main` (`pull_request_target`), uploading the PR's files without running any of them.

## Who can change what

- `main` is protected: changes go through a pull request with one approval from someone
  other than the last pusher, and the `check` job must pass. Only org admins can merge, and
  admins may also push to `main` directly.
- `production` environment: deploys only from `main`.
- `preview` environment: also `main` only; it's reached through `preview.yml`, which a PR
  can't change. When reviewing a PR that touches `.github/` or `scripts/`, read it closely:
  after merge it runs with the token.

**By hand** (same command the pipeline runs):

```sh
export CLOUDFLARE_API_TOKEN=...   # Pages Edit on the account
export CLOUDFLARE_ACCOUNT_ID=...
./deploy.sh             # production: akasaquantlabs.com
./deploy.sh --preview   # a *.aql-site.pages.dev preview URL
```

## Rules for the copy

Results, never method. The CSP in `_headers` allows only the site's own images and
stylesheet: if you add a script, font, or external image, update the CSP with it.

## History

Moved out of `transmission-line-optimization/site/` (added in PR #293, commit `e96fb61`).
Background: `docs/plans/DOMAIN_LAYOUT.md` in that repo.
