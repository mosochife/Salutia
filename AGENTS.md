# AGENTS.md - Architectural Rules & Sub-Agent Swarm Configuration

## Salutia Architecture Overview

**Salutia** is a Python/Flask application for Nigerian schools and hotels to send
greetings and announcements via SMS and Email. The codebase follows a modular
Flask blueprint structure with separation of concerns between data logic,
guardrails, delivery providers, and HTTP handlers.

### Key architectural patterns:

- **Application factory** (`app/__init__.py`: `create_app()`) – config-driven
  initialization with `ConsoleProvider` for testing and `LiveProvider` for
  production (Brevo email + Termii SMS).
- **Consent-aware guardrails** (`app/messaging.py`) – `skip_reason()` checks
  for address existence, opt-out status, and consent timestamp before any send
  attempt. Consent is tracked per-channel (`email_consented_at`,
  `sms_consented_at`) and per-contact.
- **Provider pattern** (`app/config.py`, `app/messaging.py`) – LiveProvider
  delegates to Brevo (SMTP email) or Termii (REST SMS) based on `.env`
  configuration; falls back to `ConsoleProvider` when keys are unset.
- **Nigerian SMS guardrails** (`app/messaging.py`: `analyze_sms()`) – estimates
  message part count and warns about non-GSM characters that drop the per-SMS
  limit from 160 to 70 characters.
- **SQLAlchemy ORM** with multi-tenancy – `Organisation` / `User` / `Contact`
  / `Message` / `SendLog` models; contacts are scoped by `org_id`; every send
  is recorded in `send_log`.
- **pytest test suite** (`tests/`) – 5 test files covering models, auth,
  compose, contacts, and messaging; all tests use an in-memory SQLite database
  and the `ConsoleProvider`.

## Sub-Agent Swarm Workflow

When working on this project, the following custom sub-agents are available
for parallel dispatch:

| Agent | Role |
|-------|------|
| `architect` | Read‑only / planning sub‑agent. Responsible for system design,
  file‑structure overview, architecture diagrams, and technology‑stack
  decisions specific to the Flask/Salutia codebase. Does **not** modify files
  directly. |
| `ui-builder` | Front‑end specialist. Handles responsive UI, layout, styling, and
  template implementation using Jinja2/HTML. Works within the existing Flask
  template structure. |
| `content-engineer` | Copywriting, SEO metadata, structured data, and project
  showcase logic. Manages content files, README.md, and // TODO: Director
  customize comments. |
| `qa-reviewer` | Code review, accessibility, Python linting, and test
  verification. Runs `pytest`, validates Python imports, checks guardrail
  logic, and ensures deploy‑ready quality. |

### Dispatching Sub‑Agents

- Use the `subagent` tool to spawn an agent, e.g.:

  ```bash
  subagent:type=architect --prompt "Outline the directory structure and
  recommend where to add a new SMS consent guardrail."
  ```

- Multiple agents may be started concurrently; they run in separate sessions
  and report back via `<background-result>` messages.
- After each agent finishes, review its output before proceeding with any
  file edits.

### Workflow Example

1. **Architect** produces a design brief or file‑structure map, noting where
   new guardrail logic or ORM changes belong.
2. **UI‑Builder** creates or updates Jinja2 templates, ensuring consent checkbox
   fields and CSV upload patterns match the existing forms.
3. **Content‑Engineer** writes or updates README.md release notes, TODO comments,
   and SEO‑ready project descriptions.
4. **QA‑Reviewer** validates the implementation by running `python3 -m pytest -q`,
   checking that `skip_reason()` logic holds, and confirming that provider falls‑back
  to ConsoleProvider when Brevo/Termii keys are absent.

All edits must follow the rules in this file, and each change should be committed
clearly once all relevant agents have signed off.
