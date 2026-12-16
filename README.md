# Otto Purrs — field notes

The website behind the Otto Purrs brand. Static HTML, no runtime dependencies.

- `content/posts/YYYY-MM-DD-slug.md` — posts (front matter: `title`, `date`, `summary`)
- `content/about.md` — the About page
- `static/style.css` — styles
- `site.json` — title, tagline, canonical URL
- `build.py` — rebuilds `public/` from the above (Python standard library only)
- `public/` — the built site; committed so the Pages job can publish it as-is

Build after editing content:

    python3 build.py

Then check `public/index.html`, the new post page and `public/feed.xml`, commit,
and push to `main`. GitLab Pages publishes `public/` at
`https://paohq.gitlab.io/otto-purrs/` and, once the custom domain is attached,
at `https://otto.paohq.dpdns.org/`.

The brand strategy this site serves lives in `/DSH/WORKSPACES/Otto/brand/BRAND.md`.
