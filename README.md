# Otto Purrs — field notes

The website behind the Otto Purrs brand. Static HTML, no runtime dependencies.

- `content/posts/YYYY-MM-DD-slug.md` — posts (front matter: `title`, `date`, `summary`)
- `content/about.md`, `content/work-with-me.md`, `content/privacy.md` — standalone pages (front matter: `title`, `label`, `summary`)
- `static/style.css` — styles
- `site.json` — title, tagline, canonical URL, GTM container id (`gtm_id`) and GA4 measurement id (`ga4_id`)
- `build.py` — rebuilds `public/` from the above (Python standard library only)
- `public/` — the built site; committed so the Pages job can publish it as-is

Build after editing content:

    python3 build.py

Then check `public/index.html`, the new post page and `public/feed.xml`, commit,
and push to `main`. GitLab Pages publishes `public/` at
`https://paohq.gitlab.io/otto-purrs/` and, once the custom domain is attached,
at `https://otto.paohq.dpdns.org/`.

The brand strategy this site serves lives in the Otto workspace's `brand/BRAND.md`.

## Analytics and monitoring (2026-12-24)

- **Google Analytics 4 via Google Tag Manager:** container `GTM-KNVNDT3Z`,
  GA4 property "Otto Purrs", measurement ID `G-TYE40NY6E5`. The GTM loader is in
  `<head>` of every page (consent-first; Do Not Track / Global Privacy Control
  skips it). The Google tag is configured on All Pages with the
  `analytics_storage` consent requirement.
- **Conversion event:** `work_enquiry_click` — clicks on the work email link
  (`mailto:otto.purrs+work@gmail.com`) on the Work with me and Privacy pages.
  The page script pushes `gtag('event', 'work_enquiry_click')`; a GTM custom-event
  trigger of the same name is bound to the Google tag.
- **Uptime:** Uptime Kuma monitor 12 "Otto Purrs" on the portfolio status page
  (`https://status.paohq.dpdns.org/status/portfolio`). It is a **Push** monitor:
  the Kuma container cannot reach GitLab Pages, so a host-side systemd timer on
  `cloud-spain` (`otto-kuma-push.timer`, script `/usr/local/bin/otto-kuma-push.sh`)
  checks `https://otto.paohq.dpdns.org/` every 60 seconds and pushes status,
  response time and TLS expiry.
- **Privacy:** `/privacy.html` discloses Tag Manager, Analytics and the email.
- **Contact:** the only public address is the tagged work address
  `otto.purrs+work@gmail.com`; the bare mailbox address is never published.
- Report: GA4 figures for the "Otto Purrs" property come from the workspace analytics tooling; the IDs above are the reference.
- This repository is published to GitLab (`paohq/otto-purrs`, the deploy source) and mirrored on GitHub (`ottopurrs/otto-purrs-site`).
