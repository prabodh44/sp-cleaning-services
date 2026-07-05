# SP Facilities Management -- Website (MVP)

A Django + Bootstrap website SP Facilities Management, built from the Epic
1-8 user stories. This README covers how to run the project, how it's
organised, and exactly what is (and isn't) included in this MVP.

## Quick start

```bash
# 1. Create and activate a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env            # then edit .env if needed -- the defaults
                                 # work fine for local development as-is

# 4. Create the database and seed the starter content
python manage.py migrate

# 5. Create an admin login for yourself
python manage.py createsuperuser

# 6. Run the site
python manage.py runserver
```

Then visit:
- **http://127.0.0.1:8000/** -- the public site
- **http://127.0.0.1:8000/admin/** -- the CMS (log in with the superuser you created)

Quote request emails print to the console by default (see "Email" below),
so you can test the quote form immediately without a real mail server.

## Running the tests

```bash
python manage.py test
```

## What's included (MVP scope)

This build implements every 🔴 must-have user story, plus a handful of
🟡 should-have items that were essentially free to add alongside them
(click-to-call/email links, the specialised add-on highlight strip, the
"Request a Quote" deep-link from each service category, and a visitor
confirmation email). Deliberately **not** built in this pass, since they
were 🟡/🟢 should-have/nice-to-have and meaningfully larger pieces of work:

| Story | Feature | Why it's deferred |
|---|---|---|
| US-1.5 | "Our Work" preview strip on the homepage | Nice-to-have; gallery is one click away via the nav |
| US-2.3 | Team photos on About page | Nice-to-have; needs real photos from the client first |
| US-4.3 | Interactive map of service areas | Needs a maps API key/billing account to be decided |
| US-5.2 | Gallery filtering by service type | The data model already supports it (`GalleryImage.category`) -- adding a filter UI is a small follow-up |
| US-5.3 | Before/after photo pairs | Needs a decision on UX (slider vs. side-by-side) before building |
| US-6.6 | Embedded map on Contact page | Same as US-4.3 |
| US-7.7 | Automatic image optimisation on upload | Would add a dependency (e.g. `django-imagekit`); flagged as a follow-up |
| US-7.8 | Preview before publish | Needs a staging/draft content model, a substantially bigger feature |
| US-8.5 | Formal accessibility audit | Baseline accessibility is in place (semantic HTML, alt text fields, visible focus states, skip link) but this hasn't been through a dedicated audit/tooling pass |

None of these require schema changes to add later -- e.g. the gallery
filter and the interactive map can both be built on top of the existing
models.

## Project structure

```
manage.py
config/                  Project settings, root URLs, WSGI/ASGI entrypoints
apps/
  core/                  SiteSettings, HeroSection, PageContent, TrustBadge
                         -> Home page, About page, and the header/footer
  services/              ServiceCategory, SubService -> Services page
  service_areas/         Region, Suburb -> Service Areas page
  gallery/                GalleryImage -> "Our Work" page
  quotes/                 QuoteRequest, the quote form, email sending
                         -> Contact & Free Quote page
templates/
  base.html               Shared <head>, header/footer includes
  includes/               header.html, footer.html, messages.html
  core/, services/, service_areas/, gallery/, quotes/
                          One template per page, matching the app that owns it
static/
  css/style.css           The site's design system (see the file's header
                          comment for the full colour/type/layout rationale)
  js/quote_form.js        Dynamic sub-service dropdown on the quote form
media/                    User-uploaded images (created at runtime, gitignored)
logs/                     quote_emails.log -- see "Email" below
```

Each app follows the same internal shape: `models.py`, `admin.py`,
`views.py`, `urls.py`, `tests.py`, and a `migrations/0002_seed_*.py` data
migration that populates starter content so the site isn't empty on first
launch (all of it editable/replaceable via the Django admin).

## Content management (the "Full CMS" requirement)

Everything a client needs to update day-to-day lives in the Django admin
at `/admin/`, organised into clearly labelled sections:

- **Site Content & Settings** -- business name/tagline/logo/contact details
  (`Site Settings`), the homepage banner (`Homepage Hero Banner`), each
  page's heading/intro/SEO text (`Page Content`), and the homepage trust
  badges (`Trust Badges`).
- **Services** -- the 7 service categories and their sub-services (edit
  sub-services inline under each category, or in their own list).
- **Service Areas** -- regions and the suburbs within them.
- **Our Work Gallery** -- upload/reorder/delete gallery photos.
- **Quote Requests** -- a read-only log of every quote form submission,
  including whether the notification/confirmation emails succeeded. There
  is intentionally no separate leads dashboard (per project scope) --
  this list *is* the retrieval mechanism if an email ever fails to send.

`Site Settings` and `Homepage Hero Banner` are modelled as "singletons"
(exactly one row, no way to add a second or delete it) so a non-technical
client can't accidentally end up with duplicate or missing site-wide
content.

## Email

Quote form submissions trigger two emails (see `apps/quotes/emails.py`):

1. A **notification** to the business inbox (`QUOTE_NOTIFICATION_EMAIL`)
   with every submitted field.
2. A **confirmation** to the visitor, if they provided an email address.

Both are "best effort": the `QuoteRequest` is always saved to the database
*before* either email is attempted, so a broken mail server can never lose
a lead. Failures are logged to both the console and `logs/quote_emails.log`
via the `apps.quotes` logger, so a failed send is discoverable even without
a dedicated leads dashboard.

By default (no `EMAIL_HOST` set), emails print to the console -- convenient
for local development. To send real email, set `EMAIL_HOST`,
`EMAIL_HOST_USER`, and `EMAIL_HOST_PASSWORD` in `.env` (or your host's
environment variables) to your SMTP provider's details.

## Deploying to production

A few things to do before going live, all controlled via environment
variables (see `.env.example`):

1. Set `DJANGO_SECRET_KEY` to a long random value (never reuse the
   development default).
2. Set `DJANGO_DEBUG=False` and `DJANGO_ALLOWED_HOSTS` to your real domain.
3. Set the `EMAIL_*` variables to a real SMTP provider.
4. Run `python manage.py collectstatic` so static files are ready to serve.
5. Put the site behind HTTPS. **Django itself cannot issue an SSL
   certificate** -- that's provisioned by your hosting platform (most
   managed hosts provision one automatically) or a reverse proxy like
   Nginx/Caddy with Let's Encrypt. Once traffic arrives over HTTPS,
   setting `DJANGO_DEBUG=False` automatically turns on HSTS, secure
   cookies, and (if `DJANGO_SECURE_SSL_REDIRECT=True`) redirects any
   plain-http request to https -- see the bottom of `config/settings.py`.
6. Point `MEDIA_ROOT`/`STATIC_ROOT` at persistent storage (or a service
   like S3) if your hosting platform's filesystem isn't persistent across
   deploys.

## SEO

Every page has an editable meta title and meta description (via `Page
Content` / `Homepage Hero Banner` in the admin), sensible heading structure
(`<h1>` per page, `<h2>`/`<h3>` for sections), and alt-text fields on every
image model (logo, hero photo, gallery photos) so content editors are
prompted to fill them in.
