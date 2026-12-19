# Salutia

Salutia is a lightweight greeting and announcement platform built for **Nigerian schools and hotels** to send seasonal greetings and notices via **SMS** and **Email** with built-in consent tracking, Nigerian SMS length/encoding guardrails, and an auditable send log.

## Features

- **Multi-Tenant Accounts:** Organisations (`school` or `hotel`) with authenticated staff dashboards.
- **Consent-Aware Contacts & CSV Bulk Upload:**
  - Stores email and/or `+234` phone numbers with explicit consent timestamps and opt-out checks.
  - Bulk CSV uploader (`/contacts/upload`) automatically converts Nigerian local formats (`0803...`, `234803...`) to `+234803...` and skips duplicates safely.
- **Nigerian SMS Guardrails & Live Character Counter:**
  - Warns in real time when a message exceeds **160 GSM-7 characters** or contains **emojis/non-GSM characters** (which drop Nigerian carrier limits to **70 characters** and multiply SMS page billing).
- **Safe Batch Sending & Send Log:**
  - Previews eligible vs. skipped contacts per channel before sending.
  - Records every attempt (`sent`, `skipped`, `failed`) in `send_log` and prevents accidental duplicate sends to the same recipient.
- **Swappable Delivery Providers:**
  - Uses `ConsoleProvider` automatically in tests and local development when API keys are unset.
  - Supports **Brevo** (Email) and **Termii** (Nigerian DND-compliant SMS) via `.env`.
- **AI Greeting Generator:**
  - Generates personalized seasonal greetings for Nigerian Schools and Hotels using built-in template synthesizer (no API key required).
  - Falls back to OpenAI/Gemini API if `OPENAI_API_KEY` or `GEMINI_API_KEY` is configured in `.env`.
  - Enforces GSM-7 ASCII compliance (`<= 160` chars when `sms_safe=true`) and preserves `{name}` and `{org}` placeholders.
  - Supports multiple occasions: *Term Resumption, PTA Meeting, Exam Success, Independence Day, Eid Mubarak, Christmas, New Year, VIP Welcome, Weekend Offer*.

## Quick Start

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the test suite
python -m pytest -q

# 4. Start the local server
python run.py

# (Optional) Start on port 5001, accessible on the local network
./run_salutia.sh
```

Open `http://127.0.0.1:5000` in your browser to create your school or hotel account.

## Rebuilding the CSS

Templates use Tailwind utility classes, compiled locally (no CDN).

```bash
mkdir -p bin
curl -sLo bin/tailwindcss https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-linux-x64
chmod +x bin/tailwindcss
./bin/tailwindcss -i app/static/css/tailwind.src.css -o app/static/css/tailwind.css --minify
```

Rerun the last command after adding or changing Tailwind classes in a template.

## Going Live with Brevo & Termii (Optional)

Create a `.env` file in the project root (never commit `.env` to Git):

```env
SECRET_KEY=replace-with-a-random-secret
BREVO_API_KEY=your_brevo_v3_api_key
BREVO_SENDER_EMAIL=greetings@yourdomain.com
BREVO_SENDER_NAME=Salutia
TERMII_API_KEY=your_termii_api_key
TERMII_SENDER_ID=YourApprovedID
TERMII_CHANNEL=dnd
```

> **Nigerian SMS Note:** Register your Alphanumeric Sender ID on Termii early (approval typically takes 3–7 business days) and use the `dnd` channel so messages reach numbers on MTN/Airtel/Glo/9mobile Do-Not-Disturb lists.

## AI Greeting Generator

The AI Greeting Generator can be accessed via the **New Greeting** page or the `/messages/ai-draft` endpoint.

### Usage (Web UI)

1. Log in to your Salutia account.
2. Go to **Messages** → **New Greeting**.
3. Click the **✨ Draft with AI** panel.
4. Fill in the fields:
   - **Organisation Name** – e.g., "Bright School" or "Golden Tulip Hotel"
   - **Organisation Type** – School or Hotel
   - **Occasion** – Select from the dropdown:
     - *School: Term Resumption*
     - *School: PTA General Meeting*
     - *School: Exam Success Wishes*
     - *School: Independence Day*
     - *School: Eid Mubarak*
     - *School: Christmas Greetings*
     - *Hotel: VIP Guest Welcome*
     - *Hotel: Weekend Hospitality Offer*
     - *Hotel: New Year Greetings*
     - *Hotel: Christmas Greetings*
   - **Tone** – Friendly, Formal, or Celebratory
   - **SMS Safe** – Check to enforce ≤160 GSM-7 characters
5. Click **Generate Greeting** – the subject and body will be filled in automatically, and the SMS meter will update.

### Usage (API)

```bash
# POST /messages/ai-draft
# Form data:
#   org_name: Bright School
#   sender_type: school
#   occasion: school_term_resumption
#   tone: friendly
#   channel: sms
#   sms_safe: true

curl -X POST -d "org_name=Bright+School&sender_type=school&occasion=school_term_resumption&tone=friendly&channel=sms&sms_safe=true" \
  http://localhost:5000/messages/ai-draft
```

**Response (JSON):**
```json
{
  "subject": "Welcome Back to Bright School!",
  "body": "Dear [name], Bright School welcomes our students back for the new term! Classes resume Monday at 8:00am prompt.",
  "sms_info": {
    "length": 92,
    "parts": 1,
    "limit": 160,
    "is_unicode": false,
    "warnings": []
  },
  "sender_type": "school",
  "occasion": "school_term_resumption"
}
```

### Custom API (with OpenAI/Gemini)

If you set `OPENAI_API_KEY` or `GEMINI_API_KEY` in your `.env`, the endpoint can be extended to use remote LLM APIs. Currently, the built-in template synthesizer is used when no API key is configured.

### Supported Occasions

| Category | Occasion |
|---|---|
| School | Term Resumption, PTA General Meeting, Exam Success Wishes, Independence Day, Eid Mubarak, Christmas Greetings |
| Hotel | VIP Guest Welcome, Weekend Hospitality Offer, New Year Greetings, Christmas Greetings |

## Seasonal Christmas & New Year Blast

Launch a one-click Christmas & New Year greeting campaign to all eligible contacts with a single form submission.

### Features

- **Channel selection:** Email, SMS, or both simultaneously
- **Tone picker:** Formal, Warm, or SMS-safe (enforces ≤160 GSM-7 characters)
- **Organisation-aware templates:** Separate templates for schools and hotels
- **Opt-out filtering:** Automatically excludes contacts who have opted out of email or SMS
- **Deduplication:** Sends each greeting only once per contact, even when using dual-channel mode
- **GSM-7 compliance:** SMS-safe tone ensures messages stay within the 160-character per-SMS limit

### Usage (Web UI)

1. Log in to your Salutia account.
2. Go to **Messages** → **Seasonal Blast** (or click the **🎄 Send Christmas & New Year Greetings** card on the dashboard or messages page).
3. Select the delivery **channel** (Email, SMS, or Both).
4. Select the **tone** (Formal, Warm, or SMS-safe).
5. Click **Launch Seasonal Blast** — the system will create a message and send greetings to all eligible contacts.
6. View results on the message detail page, which shows sent/skipped/failed counts per channel.

### Templates

The blast uses 6 pre-built templates organized by organisation type and tone:

| Tone | School | Hotel |
|---|---|---|
| Formal | School: Christmas (Formal) | Hotel: Christmas (Formal) |
| Warm | School: Christmas (Warm) | Hotel: Christmas (Warm) |
| SMS Safe | School: Christmas SMS | Hotel: Christmas SMS |

All templates use `{name}` and `{org}` placeholders that are automatically replaced with each contact's name and the organisation name.

### Test Coverage

The `tests/test_seasonal_blast.py` test suite covers:

- Form rendering and template availability
- Christmas formal/warm/SMS-safe templates for both school and hotel
- Opt-out enforcement (eligible contacts excluded)
- GSM-7 SMS-safe character enforcement
- Dual-channel (email + SMS) sending

Run `python -m pytest tests/test_seasonal_blast.py -v` to verify.

### Technical Details

- Route: `GET/POST /messages/seasonal-blast`
- Creates a `Message` record with subject/body from the selected template
- Uses `skip_reason()` guardrail to filter opted-out contacts
- SMS mode enforces `_sms_safe()` GSM-7 ASCII filtering (≤160 chars)
- Falls back to `ConsoleProvider` in testing, `LiveProvider` in production (Brevo/Termii)

## Connecting Live Email (Brevo) & Nigerian SMS (Termii)

### Prerequisites
- Python installed on your machine.
- A virtual environment activated (recommended).
- Familiarity with editing a `.env` file.

### Creating the `.env` file
Create a `.env` file in the project root (never commit `.env` to Git). Use the format below as a template:

```env
SECRET_KEY=replace-with-a-random-secret
BREVO_API_KEY=your_brevo_v3_api_key
BREVO_SENDER_EMAIL=greetings@yourdomain.com
BREVO_SENDER_NAME=Salutia
TERMII_API_KEY=your_termii_api_key
TERMII_SENDER_ID=YourApprovedID
TERMII_CHANNEL=dnd
```

### Brevo (Email) setup
1. **Sign up at Brevo** – Go to <https://www.brevo.com> and create a free account.
2. **Get API key** – After logging in, navigate to **Settings → API & SMTP** and generate a **V3 API key**.
3. **Configure sender details** – In the same section, set your verified sender email (e.g., `greetings@yourdomain.com`) and sender name (e.g., `Salutia`).
4. **Add to `.env`** – Populate the following variables:
   - `BREVO_API_KEY`: the key you generated.
   - `BREVO_SENDER_EMAIL`: the verified sender email.
   - `BREVO_SENDER_NAME`: the name recipients will see.

### Termii (Nigerian SMS) setup
1. **Sign up at Termii** – Register at <https://www.termii.com> using a valid Nigerian phone number.
2. **Get API key** – In the Termii dashboard, locate **API Keys** and generate a new key.
3. **Set sender ID** – Register an alphanumeric Sender ID (e.g., `SALUTIA`) via the dashboard; approval typically takes 3‑7 business days.
4. **Channel configuration** – Use the `dnd` channel so messages respect the Do-Not-Disturb lists on MTN, Airtel, Glo, and 9mobile.
5. **Add to `.env`** – Populate:
   - `TERMII_API_KEY`: the generated key.
   - `TERMII_SENDER_ID`: your approved alphanumeric ID.
   - `TERMII_CHANNEL`: keep as `dnd` (the default).

### Verification
- After saving the `.env` file, start the server (`python run.py`) and log in.
- The dashboard should display **badges** or status indicators next to the Email and SMS modules showing “Live” when the respective API keys are present and valid.
- Send a test greeting; you should receive an email via Brevo and an SMS via Termii (subject to rate limits).

### Security note
- The `.env` file is listed in `.gitignore` by default; **never** commit it to version control.
- Keep your API keys secret and rotate them if exposure is suspected.

---
*End of guide*