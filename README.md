# EmpressAsh

Website for EmpressAsh: tarot, oracle and rune readings with Ash. A small Python (FastAPI) app on Render, with a SQLite database on a Render disk.

## What it does

- **Readings:** 16 spreads, each with its own page, in three formats (video, voice, written) with INR and USD prices. The currency follows the visitor's location (INR in India, USD elsewhere), looked up from their IP address with an offline country database; the time zone is only a fallback. Checkout uses the same rule on the server, so visitors outside India can't pay the INR price.
- **Checkout:** the client fills in name, email, mobile, date of birth and question; the server creates a Dodo Payments checkout for the exact price and sends them to pay. Dodo's webhook marks the order paid. Live video/voice readings show "Coming soon" until `LIVE_READINGS_OPEN=true`; after paying for a live reading the client is sent to `CAL_LINK` to pick a time.
- **Reading room (`/room/<private link>`):** after paying, the client lands on their own private page. It shows progress (received, Ash is reading, ready), Ash's written reading with an optional voice or video link, and a message thread with Ash. For live sessions it shows the Cal.com calendar right on the page. Rooms are remembered on the client's device under **My readings** (`/my-readings`). Ash writes readings and replies from **Admin → Orders → Write reading**.
- **No free readings or bundles:** both were retired (December 2026 call). Old `/join`, `/r/CODE` and `/bundles` links redirect to the daily card and the readings.
- **Readings as tarot cards:** each spread is a card that is dealt in as it scrolls into view, tilts and glows under the cursor, and turns over to show its formats and prices.
- **Daily card (`/daily-card`):** each visitor draws one random card from the full 78-card deck, with its own affirmation. One draw a day: the server keeps the draw against a random visitor ID (cookie, also kept in the browser's storage so clearing cookies doesn't give a new card), and a new draw opens at midnight IST. Flip animation, share buttons (WhatsApp, LinkedIn, and a "Save image" that opens the phone's share sheet for Instagram) and comments.
- **Ask the cards (`/practice`):** visitors shuffle the deck, pick three cards from a fan, write their own reading, then reveal each card's meaning. Shareable as an image, with a comment thread.
- **Reviews (`/reviews`):** clients leave a review; it appears on the site and homepage only after Ash publishes it in the admin.
- **Stories (`/stories`):** written from Ash's own journal entries. Ash writes them in **Admin → Journal stories** (entry date, title, story; draft or published). Markdown files in `content/stories/` still work too. Comments on each story.
- **Instagram button:** a floating button opens a popup that sends people to their daily card (and to Ash's Instagram when `INSTAGRAM_URL` is set). Visitors arriving from Instagram see it once a day; link Ash's bio to `https://empress-ash.com/?from=instagram`.
- **Admin (`/admin`):** password login; orders, journal stories, earlier sign-ups, birthdays of clients this month (with ready-to-send WhatsApp and email birthday messages), reviews to publish, comments (hide/show), mark readings delivered, CSV export of members and orders.
- Wand cursor, drifting embers, snow and a few dragonflies, 18+ check on first visit, WhatsApp button, dark 1800s theme in Ash's palette.

## Security and safety

- **Payments:** prices are set on the server; the API key is only sent to `*.dodopayments.com` over https; clients are only ever redirected to a Dodo checkout link. Webhooks must carry Dodo's signature. A payment only marks an order paid if it came through that order's own checkout, or covers its amount and currency; anything else is held as **review** for Ash to check in the admin. Refunds and disputes update the order.
- **Browser protection:** strict Content Security Policy with per-request nonces, no framing (clickjacking), HSTS, no caching of rooms, checkout or admin. Markdown in readings and stories can't run scripts.
- **Admin:** login is rate limited per visitor and site-wide; changing `ADMIN_PASSWORD` signs out every browser. The admin warns if the password is shorter than 12 characters.
- **Conduct:** live bookings require agreeing to the conduct rules (no hate speech, sexual remarks, nudity, harassment or recording; see `/policies#conduct`). Clients can **Report a problem** from their room; Ash can **Block this person** from an order page (stops booking, joining and messaging by email and mobile). Comments with hateful or sexual words are hidden until Ash shows them; such room messages are flagged.
- Tests: `pip install pytest && python -m pytest tests`.

## Run locally

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
ADMIN_PASSWORD=dev uvicorn app.main:app --reload
# http://localhost:8000
```

Without Dodo settings the site works, and checkout says online payment is being set up.

## Where to change things

| What | Where |
|---|---|
| Readings, descriptions, prices (`None` = on request) | `app/catalog.py` |
| Page text | `app/templates/*.html` (placeholders marked `PLACEHOLDER`) |
| Colours and fonts | top of `app/static/css/styles.css` |
| Photos | `app/static/images/` (run `scripts/compress-images.sh` first) |
| Stories | `content/stories/*.md` |
| Contact details, social links, payment keys, switches | Render environment variables (below) |

## Deploy on Render

1. **New → Blueprint**, pick this repo. `render.yaml` creates one Starter web service ($7/month) with a 1 GB disk for the database (about $0.25/month).
2. Fill in the environment variables Render asks for:

| Variable | What to put |
|---|---|
| `SITE_URL` | `https://empress-ash.com` (set in `render.yaml`) |
| `ADMIN_PASSWORD` | a long password for `/admin` |
| `DODO_PAYMENTS_API_KEY` | API key from Dodo (Developer → API keys). Never put it in code or chat. |
| `DODO_PAYMENTS_MODE` | `test_mode` while testing, `live_mode` to take real payments |
| `DODO_PRODUCT_INR` / `DODO_PRODUCT_USD` | Optional. Not needed if you press **Create products in Dodo** in the admin, which makes one product per reading, format and currency and remembers the IDs. Otherwise, two Pay What You Want products (INR and USD) used as a fallback. |
| `DODO_PAYMENTS_WEBHOOK_KEY` | In Dodo, add a webhook to `https://<SITE_URL>/webhooks/dodo` for payment events and paste its secret here |
| `LIVE_READINGS_OPEN` | `false` until live calls launch, then `true` |
| `CAL_LINK` | Cal.com event link for live sessions, e.g. `https://cal.com/ash/reading` (see below) |
| `CONTACT_EMAIL`, `CONTACT_PHONE`, `CONTACT_WHATSAPP` | public contact details; WhatsApp as digits, e.g. `919876543210` |
| `INSTAGRAM_URL` | Ash's Instagram, set in `render.yaml` |
| `YOUTUBE_URL`, `TELEGRAM_URL` | social links (optional) |

`SECRET_KEY` is generated by Render automatically.

### Domain: empress-ash.com (GoDaddy)

`render.yaml` adds `empress-ash.com` to the live service (Render adds `www.empress-ash.com` and redirects it to the main address). In GoDaddy, **Domain → DNS → DNS Records**:

| Type | Name | Value |
|---|---|---|
| A | `@` | `216.24.57.1` (Render) |
| CNAME | `www` | the live service's `….onrender.com` address |

Delete any other `A` record on `@` (GoDaddy's parked page) and any `AAAA` records. Render then verifies the domain and issues the HTTPS certificate. In Dodo, point the webhook at `https://empress-ash.com/webhooks/dodo`.

### Free 1:1 video with Cal.com

Cal.com's free plan covers everything live readings need:

1. Sign up at cal.com and connect Google Calendar (so bookings block your calendar and clients get invites).
2. Create an event type, e.g. "Live reading", with your hours (Thursday–Sunday, 6–8pm IST) and the session length.
3. Under **Location**, pick **Cal Video** (free, runs in the browser, nothing to install) or **Google Meet** (free with a Google account).
4. Put the event's link in `CAL_LINK`. The reading room then shows that calendar after payment, already filled in with the client's name, email and order number.

Clients get a calendar invite with the video link, and Cal.com's confirmation and calendar reminders cover the rest.

### Staging (test copy)

The Blueprint also creates `empressash-staging` on Render's free plan. It always runs Dodo in test mode, so use it to try changes and test card payments before they reach the live site. It sleeps after 15 minutes without visitors (the first visit then takes about a minute) and its database resets on every deploy. Fill in `SITE_URL` with its own `onrender.com` address and use Dodo **test** keys and products there. If you don't want it, delete it in Render; the live site is unaffected.

Ask Dodo to confirm tarot readings are allowed under their acceptable-use policy before switching to live mode.
