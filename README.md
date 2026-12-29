# Violetly | Django agency landing page

One Django 5.2 application, one route, no database, CMS, JavaScript dependencies or third-party asset requests. The booking form emails a request for a conversation. It does not reserve a calendar slot or store submissions.

## Run locally

Use Python 3.12 with pip and venv. From the directory containing manage.py on macOS or Linux, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
DJANGO_DEBUG=1 python manage.py runserver
```

Visit http://127.0.0.1:8000/ and fill out the form with test data. Development prints the message to the terminal. No migrations are needed. Debug mode is opt-in and must stay off on a public server.

## Test

```sh
python manage.py test
DJANGO_DEBUG=1 python manage.py check
```

Tests use Django's temporary in-memory email backend. They cover page content, static resources, missing template artwork, validation, CSRF, delivery, SMTP failure and error pages. Check the navigation, scrolling, keyboard focus, footer overlays and form at 320, 390, 768 and 1440 pixels. Verify the pointer is native on touch devices and with reduced motion enabled. With JavaScript disabled all main content and the form remain available.

## Customise before publication

- agency/content.py holds NAME, EMAIL, PHONE, SOCIALS, SERVICES, PROJECTS and PAGES. Replace fictional contact data, platform home URLs and example policy text. Review privacy, terms and refunds for your business. CONTACT_EMAIL overrides EMAIL for both display and delivery.
- agency/templates/home.html holds hero copy, metadata, the sample travel website and illustrative analytics, feature copy and callout. All mock figures are fictional. agency/templates/icons.html holds the SVG symbols.
- agency/static/agency/ holds mark.svg, the three example illustrations, site.css and site.js. Put project screenshots here and change each image filename in PROJECTS. Use roughly 3:2 landscape artwork. Empty or missing images fall back to the project name. The hero background uses japan.svg independently. Keep it in place or update the CSS reference.
- agency/views.py validates the form and sets the email subject and message. config/settings.py controls deployment. Django discovers 404.html and 500.html when debug is off.

## Deploy on a Python host

Use a Linux WSGI service behind an HTTPS reverse proxy. The standalone preview is for inspection only. A static-only host cannot run the form. Install requirements as above. Set these environment variables through the hosting provider for both build and runtime. No .env loader is included.

| Variable | Value |
| --- | --- |
| DJANGO_SECRET_KEY | A unique private value generated once with the command below |
| DJANGO_ALLOWED_HOSTS | Comma-separated hostnames without protocols or paths |
| DJANGO_DEBUG | 0 |
| TRUST_PROXY | 1 only if the trusted proxy strips incoming X-Forwarded-Proto and sets it to the actual client scheme |
| CONTACT_EMAIL | Real agency inbox |
| DEFAULT_FROM_EMAIL | Verified sender address |
| EMAIL_HOST, EMAIL_PORT | SMTP server and STARTTLS port, usually 587 |
| EMAIL_HOST_USER, EMAIL_HOST_PASSWORD | SMTP credentials from your mail provider |

Generate the secret locally and keep it in the host's secret store.

```sh
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Run these from the application root with production variables set.

```sh
python manage.py collectstatic --noinput
python manage.py check --deploy
gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2 --timeout 30
```

Restrict the Gunicorn listener to the proxy network. Preserve the Host header and forward the original HTTPS scheme to prevent redirect loops. Production enables HTTPS redirects, secure cookies and one hour of HSTS. WhiteNoise serves compressed, fingerprinted assets. Rebuild static files and restart workers after changes. Rate-limit POST requests to / at the proxy and avoid caching the HTML containing the CSRF token. Monitor 503 responses for mail delivery issues.

After deployment, check the HTTPS homepage, static assets, an unknown URL and a test booking from an address and phone number you control. Confirm the request reaches the agency inbox and replies go to the entered address. If SMTP is unavailable, the page offers direct email instead.

## Interactive contact flow

Contact Us opens a native dialog. Book a Call links to the page form. The same form moves between both locations, keeping unsent changes until navigation or refresh. On a server-side error the response returns to the inline form with submitted values and feedback. Without JavaScript the links still reach the inline form. The header folds below 941 CSS pixels when JavaScript is available.

Edit WEBSITE_TYPES in agency/content.py for dropdown choices. Configure the form fields, phone validation and delivered message in agency/views.py. Name, website type, phone (7–15 digits) and email are required. Details are optional and limited to 2,000 characters. Service and template links suggest text in the details field. Use test data only when debugging because console email includes the whole enquiry.

Check opening and closing with Escape, a partially filled form, phone validation and using the menu with a keyboard. The cursor uses the native pointer over form fields, in the dialog, on touch hardware and under reduced motion.

## Project type illustrations

The four entries in SERVICES in agency/content.py control display order, titles, enquiry suggestions and descriptions. Keep each key with its matching illustration. The image in agency/static/agency/services.png is a single square sheet of four square scenes. The top row is development and search, and the bottom row is management and AdSense. The .art-* rules in site.css select the quadrants. Use the same layout when replacing the image and run collectstatic again.

With motion enabled, the section stays below the header while native scrolling changes the active scene. Numbered controls can jump to a service. Check scrolling in both directions, jumping to Templates, and opening the enquiry form on each scene. Short windows, reduced motion, browsers without inert support and disabled JavaScript get all four rows in reading order.
