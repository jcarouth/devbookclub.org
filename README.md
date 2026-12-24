# devbookclub.org

Frozen static archive of the Dev Book Club site (2014–2021), served from
Cloudflare Pages.

The club is no longer active. In December 2026 the live site was mirrored
and frozen: forms (newsletter, contact, RSVP) were removed along with the
RSVP pages, and their old URLs redirect to the homepage (`public/_redirects`).
See `scripts/freeze.py` for exactly what changed.

The original Jigsaw + Laravel Mix source is preserved at the git tag
`jigsaw-source-final`.

## Deploy

    op run --env-file=.env.op -- ./deploy.sh            # production
    op run --env-file=.env.op -- ./deploy.sh preview    # preview URL only

## Infrastructure

The Pages project, custom domain and DNS are managed in Terraform in the
`cloudflare-infra` repo. Email (Proton Mail, Amazon SES) DNS records are
there too and are unaffected by hosting.
