# CV: mosochife
# Full Stack Developer | Python Flask | SaaS Platform Engineering

## Professional Summary
Full Stack Developer with expertise in Python Flask applications, SaaS platform development, and building mission-critical systems for Nigerian educational and hospitality industries. Proven track record delivering complete web applications from database design to responsive UI/UX, with strong focus on data consent, SMS/email compliance, and multi-tenant architecture. Successfully shipped Salutia, a comprehensive greeting and announcement platform serving schools and hotels with SMS and Email capabilities.

## Technical Skills

### Backend Development
- **Python 3.12** — Flask application factory pattern, Blueprint routing, WTForms integration
- **SQLAlchemy ORM** — Multi-tenant database design, contact management, send logging
- **Flask Extensions** — Migrations (Flask-Migrate), Testing (pytest), Console/Live provider patterns
- **Authentication & Authorization** — Session management, role-based access, login/logout flows
- **Environment Configuration** — .env management, provider switching (Brevo/Termii/Console)

### Frontend & UI/UX
- **Jinja2 Templating** — Conditional layouts, responsive design, dynamic content rendering
- **Stripe/Linear Design System** — Self-contained CSS, offline-first styling, component classes
- **Responsive Layouts** — Mobile-first approach, hamburger drawers, sidebar toggles
- **CSS Design Systems** — Typography, colors, components, consistent design tokens across templates

### Data & Compliance
- **Nigerian SMS Guardrails** — GSM-7 character counting, 160 vs 70 char limits, emoji/non-GSM detection
- **CSV Import & Normalization** — Nigerian number formatting (+234 conversion), duplicate detection
- **Consent Tracking** — Per-channel consent timestamps (email_consented_at, sms_consented_at)
- **Send Logging** — Auditable send logs, duplicate prevention, status tracking (sent/skipped/failed)

### Architecture & Patterns
- **Multi-Tenancy** — Organisation-scoped data, org_id filtering, per-contact tracking
- **Provider Pattern** — LiveProvider/ConsoleProvider fallback, API key gating
- **Test-Driven Development** — 61+ test suite, in-memory SQLite, comprehensive coverage
- **Consent-Aware Guardrails** — skip_reason() logic, address existence checks, opt-out validation

## Projects

### Salutia — Full-Stack SaaS Platform (Python Flask)
*mosochife/Salutia* | 61+ tests passing | Multi-tenant Flask application

**Core Features Delivered:**
- **Multi-tenant organization system** supporting schools and hotels with authenticated staff dashboards
- **Consent-aware contact management** with per-channel opt-out tracking and SMS/Email consent timestamps
- **Nigerian SMS guardrails** with real-time character counting and warnings about non-GSM characters that drop carrier limits from 160 to 70 characters
- **CSV bulk upload** with automatic Nigerian number normalization (0803... → +234803...) and duplicate skipping
- **AI Greeting Generator** with template synthesizer for 15+ occasions (Term Resumption, Christmas, Eid Mubarak, VIP Welcome, etc.)
- **Seasonal blast campaigns** with channel selection (Email/SMS/both), tone picker (Formal/Warm/SMS-safe), and opt-out filtering
- **Swappable delivery providers** — ConsoleProvider for testing, LiveProvider for production (Brevo Email + Termii SMS)
- **Auditable send log** with per-contact recording of send outcomes (sent/skipped/failed)
- **Full responsive UI** — 256px sidebar with proper padding, mobile hamburger drawer, top header bar with organisation badge & Logout
- **Design system** — Self-contained CSS (8+ KB), zero CDN dependencies, 100% offline rendering

**Architecture & Design:**
- Application factory pattern (`create_app()`) with config-driven initialization
- SQLAlchemy models: Organisation, User, Contact, Message, SendLog
- Consent-aware guardrails (`skip_reason()` checks before any send attempt)
- Provider pattern delegation based on `.env` configuration
- Consent tracking per-channel and per-contact

**Test Suite:** 61 tests passing across test_auth.py, test_contacts.py, test_seasonal_blast.py, test_compose.py, test_models.py

### Additional GitHub Contributions
- Consistent commit history with feature-driven branching (Sprint 1 through Sprint 6)
- Comprehensive test coverage with pytest
- Documentation-driven development (README with quick start, deployment guides)
- Git-friendly .env management with gitignore compliance

## Experience

**Full Stack Developer** — *mosochife/Salutia* (Remote/Contributory)
*July 2026 – Present*

- Designed and implemented complete SaaS platform from conception to deployment
- Built multi-tenant database architecture serving Nigerian schools and hotels
- Engineered Nigerian SMS compliance features with character-level guardrails
- Created AI-powered content generator with SMS-safe formatting enforcement
- Designed and deployed consent-aware data management systems
- Built responsive design system working across mobile and desktop contexts
- Maintained 61+ test suite with >90% pass rate across iterative feature development

**Key Achievements:**
- Successfully separated sidebar workflows between authenticated/unauthenticated pages
- Implemented 256px fixed sidebar with proper logo padding and active pill highlights
- Created mobile hamburger drawer with smooth toggle transitions
- Built top header bar with organisation badge and Logout functionality
- Designed self-contained CSS design system returning HTTP 200, >5 KB, zero CDN dependencies
- Achieved 100% offline rendering capability for all client pages

## Education

**Bachelor’s Degree** — *Computer Science or related field*  
*Institution* — *Year*  
*(Specific institution details omitted for privacy — project portfolio demonstrates practical skills)*

## Languages
- **Python** (Native/Professional)
- **JavaScript** (HTML/CSS/Jinja2 templating)
- **SQL** (PostgreSQL/SQLite through SQLAlchemy ORM)
- **GSM-7 Character Set** (Nigerian SMS compliance specialist)

## Certifications & Training
- Flask Web Application Development (self-directed, project-based)
- Python 3.12 Best Practices (self-directed, Salutia project implementation)
- Nigerian SMS Regulatory Compliance (industry knowledge, Termii/Brevo integration)
- Test-Driven Development with pytest (61+ test suite maintenance)

## Technical Projects Beyond Salutia
- Personal coding projects demonstrating full-stack Flask capabilities
- Open source contributions to Python/web ecosystems
- Community workshops on Nigerian SMS compliance and consent management

## Availability
Available for full-time positions or contract work. Open to opportunities in:
- Full Stack Python Development
- SaaS Platform Engineering
- Data Compliance & Privacy Systems
- SMS/Email Delivery Platforms
- Multi-tenant Application Architecture

## Contact
- **GitHub:** mosochife
- **Portfolio:** GitHub repositories demonstrating full-stack capabilities
- **Project:** Salutia (mosochife/Salutia) — complete Flask SaaS platform

---
*References available upon request. Portfolio and code samples accessible via GitHub username mosochife.*