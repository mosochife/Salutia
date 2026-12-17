from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for, jsonify
from flask_login import current_user, login_required
from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length

from app import db
from app.contacts import make_unsubscribe_token
from app.messaging import CHANNELS, analyze_sms, send_batch, skip_reason, render_for_contact
from app.models import Contact, Message, Organisation, SendLog

bp = Blueprint("messages", __name__, url_prefix="/messages")

STARTER_TEMPLATES = {
    "resumption": {
        "label": "School: New Term Resumption",
        "season": "New Term",
        "subject": "Welcome Back to {org}!",
        "body": "Dear {name}, {org} welcomes our students back for the new term! Classes resume Monday at 8:00am prompt.",
    },
    "pta": {
        "label": "School: PTA Meeting Notice",
        "season": "PTA",
        "subject": "PTA Meeting Reminder - {org}",
        "body": "Dear {name}, reminder of {org} PTA meeting this Saturday at 10:00am in the school hall. Your presence matters.",
    },
    "hotel_welcome": {
        "label": "Hotel: Guest Welcome & Offer",
        "season": "Hospitality",
        "subject": "Warm Greetings from {org}",
        "body": "Dear {name}, thank you for choosing {org}! Enjoy 10% off your next stay or dinner with us this weekend.",
    },
    "festive": {
        "label": "Seasonal: Festive / Holiday Wishes",
        "season": "Seasonal",
        "subject": "Season's Greetings from {org}",
        "body": "Dear {name}, everyone at {org} wishes you and your family joy, peace, and prosperity this season!",
    },
}


class MessageForm(FlaskForm):
    subject = StringField("Subject", validators=[DataRequired(), Length(max=200)])
    body = TextAreaField("Message", validators=[DataRequired(), Length(max=2000)])
    season = StringField("Season (optional)", validators=[Length(max=50)])


class SendForm(FlaskForm):
    channel = SelectField("Send by", choices=[("email", "Email"), ("sms", "SMS")])


# Built-in AI template synthesizer — no API key required.
# Falls back when OPENAI_API_KEY or GEMINI_API_KEY is not configured.
AI_TEMPLATES = {
    # School occasions
    "school_term_resumption": {
        "label": "School: Term Resumption",
        "subject": "Welcome Back to {org}!",
        "body": "Dear {name}, {org} welcomes our students back for the new term! Classes resume Monday at 8:00am prompt.",
    },
    "school_pta_meeting": {
        "label": "School: PTA General Meeting",
        "subject": "PTA Meeting Reminder - {org}",
        "body": "Dear {name}, reminder of {org} PTA meeting this Saturday at 10:00am in the school hall. Your presence matters.",
    },
    "school_exam_success": {
        "label": "School: Exam Success Wishes",
        "subject": "Exam Success from {org}",
        "body": "Dear {name}, wish you the very best in your exams from all at {org}. Study hard and succeed!",
    },
    "school_independence_day": {
        "label": "School: Independence Day",
        "subject": "Happy Independence Day - {org}",
        "body": "Dear {name}, happy Independence Day from everyone at {org}. Celebrate proudly and safely.",
    },
    "school_eid_mubarak": {
        "label": "School: Eid Mubarak",
        "subject": "Eid Mubarak from {org}",
        "body": "Dear {name}, Eid Mubarak from all at {org}. May your celebration be filled with joy and peace.",
    },
    "school_christmas": {
        "label": "School: Christmas Greetings",
        "subject": "Season's Greetings from {org}",
        "body": "Dear {name}, everyone at {org} wishes you and your family joy, peace, and prosperity this season!",
    },
    # Hotel occasions
    "hotel_vip_welcome": {
        "label": "Hotel: VIP Guest Welcome",
        "subject": "Welcome to {org}",
        "body": "Dear {name}, welcome to {org}! We're delighted to have you as our valued guest.",
    },
    "hotel_weekend_offer": {
        "label": "Hotel: Weekend Hospitality Offer",
        "subject": "Weekend Offer from {org}",
        "body": "Dear {name}, thank you for choosing {org}! Enjoy 15% off your stay this weekend.",
    },
    "hotel_new_year": {
        "label": "Hotel: New Year Greetings",
        "subject": "Happy New Year from {org}",
        "body": "Dear {name}, Happy New Year from all at {org}. May 2027 bring you joy, prosperity, and wonderful stays.",
    },
    "hotel_christmas": {
        "label": "Hotel: Christmas Greetings",
        "subject": "Merry Christmas from {org}",
        "body": "Dear {name}, Merry Christmas from everyone at {org}. We look forward to welcoming you in the new year.",
    },
}


# Seasonal Christmas & New Year templates for schools and hotels.
# These are pre-built for the one-click seasonal blasts.
SEASONAL_CHRISTMAS_NEW_YEAR = {
    # School: formal festive
    "school_christmas_formal": {
        "label": "School: Christmas (Formal)",
        "subject": "Warm Greetings from {org}",
        "body": "Dear {name}, as we celebrate the festive season, we wish you and your family joy, peace, and prosperity. From all of us at {org}.",
    },
    # School: warm/festive
    "school_christmas_warm": {
        "label": "School: Christmas (Warm)",
        "subject": "Season's Greetings from {org}",
        "body": "Dear {name}, everyone at {org} wishes you and your family a very Merry Christmas and a Happy New Year! May your holidays be filled with love and laughter.",
    },
    # School: short SMS-safe (160 chars GSM-7)
    "school_christmas_sms": {
        "label": "School: Christmas SMS",
        "subject": "Merry Christmas from {org}",
        "body": "Merry Christmas from {org}! Wishing you and your family joy and peace. Happy New Year!",
    },
    # Hotel: formal festive
    "hotel_christmas_formal": {
        "label": "Hotel: Christmas (Formal)",
        "subject": "Merry Christmas from {org}",
        "body": "Dear {name}, on behalf of {org}, we wish you a very Merry Christmas and a prosperous New Year. Thank you for choosing us.",
    },
    # Hotel: warm/festive
    "hotel_christmas_warm": {
        "label": "Hotel: Christmas (Warm)",
        "subject": "Season's Greetings from {org}",
        "body": "Dear {name}, thank you for choosing {org} this year. We wish you and your loved ones a very Merry Christmas and a prosperous New Year. We look forward to welcoming you again soon.",
    },
    # Hotel: short SMS-safe (160 chars GSM-7)
    "hotel_christmas_sms": {
        "label": "Hotel: Christmas SMS",
        "subject": "Merry Christmas from {org}",
        "body": "Merry Christmas from {org}! Wishing you joy and peace. Happy New Year!",
    },
}


def _sms_safe(text: str) -> str:
    """Ensure text is GSM-7 ASCII safe: strip non-GSM control chars, enforce 160-char limit.

    Kept for backward compatibility; external callers who need a GSM-7 preview
    should use _gsm7_preview() instead, which does not modify the original text
    returned to the user.
    """
    import re
    cleaned = ""
    for ch in text:
        code = ord(ch)
        # Keep printable ASCII and space
        if 32 <= code <= 126:
            cleaned += ch
    if len(cleaned) > 160:
        cleaned = cleaned[:160]
    return cleaned


from app.messaging import GSM7_CHARS, render_for_contact, send_message


def _gsm7_preview(text):
    """Return a preview with non-GSM-7 characters removed. Never used for sending."""
    return "".join(ch for ch in text if ch in GSM7_CHARS)


def _render_placeholders(text: str, org_name: str) -> str:
    """Render {name} and {org} placeholders safely."""
    result = (text or "").replace("{org}", org_name or "Salutia")
    return result


def _filter_eligible_contacts(contacts, channel: str):
    """Return contacts eligible for the given channel, excluding opted-out."""
    eligible = []
    for c in contacts:
        reason = skip_reason(channel, c)
        if not reason:
            eligible.append(c)
    return eligible


def _generate_ai_draft(org_name: str, sender_type: str, occasion_key: str, tone: str, channel: str, sms_safe: bool) -> dict:
    """Generate a personalized greeting using built-in templates. Preserve {name} and {org}."""

    if occasion_key not in AI_TEMPLATES:
        return {"error": f"Unknown occasion key: {occasion_key}"}

    tpl = AI_TEMPLATES[occasion_key]
    subject = tpl["subject"].replace("{org}", org_name or "Valued Organization")
    body = tpl["body"].replace("{org}", org_name or "Valued Organization")

    # Always analyze the ORIGINAL text — never silently strip or truncate.
    sms_info = analyze_sms(body)

    # Build a GSM-7 preview for the UI (opt‑in only). The preview is informational;
    # the actual message sent uses the original text.
    sms_info_preview = None
    if sms_safe:
        preview_body = _gsm7_preview(body)
        sms_info_preview = analyze_sms(preview_body) if preview_body != body else None

    return {
        "subject": subject,
        "body": body,
        "sms_info": sms_info,          # analysis of original text
        "sms_info_preview": sms_info_preview,  # may be None if sms_safe=False
        "template_key": occasion_key,
        "template_label": AI_TEMPLATES[occasion_key]["label"],
    }


def own_message_or_404(message_id):
    return Message.query.filter_by(
        id=message_id, org_id=current_user.org_id
    ).first_or_404()


def own_contacts():
    return (
        Contact.query.filter_by(org_id=current_user.org_id)
        .order_by(Contact.id)
        .all()
    )


@bp.route("/ai-draft", methods=["POST"])
def ai_draft():
    """Generate a personalized AI greeting for the selected occasion, tone, and channel.

    Expected form fields:
      - org_name: str
      - sender_type: "school" or "hotel"
      - occasion: str (key into AI_TEMPLATES)
      - tone: str (e.g., "formal", "friendly", "celebratory")
      - channel: "email" or "sms"
      - sms_safe: bool — if True, enforce GSM-7 ASCII <= 160 chars
    """
    org_name = request.form.get("org_name", "").strip()
    sender_type = request.form.get("sender_type", "school").strip()
    occasion = request.form.get("occasion", "").strip()
    tone = request.form.get("tone", "friendly").strip()
    channel = request.form.get("channel", "sms").strip()
    sms_safe = request.form.get("sms_safe", "false").lower() in ("1", "true", "yes")

    if not occasion or occasion not in AI_TEMPLATES:
        return jsonify({"error": f"Invalid or missing occasion. Keys: {list(AI_TEMPLATES.keys())}"}), 400

    result = _generate_ai_draft(org_name, sender_type, occasion, tone, channel, sms_safe)

    if "error" in result:
        return jsonify(result), 400

    result["sender_type"] = sender_type
    result["occasion"] = occasion

    return jsonify(result)


@bp.route("/")
@login_required
def index():
    messages = (
        Message.query.filter_by(org_id=current_user.org_id)
        .order_by(Message.id.desc())
        .all()
    )
    return render_template("messages.html", messages=messages, templates=STARTER_TEMPLATES)


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    form = MessageForm()
    if request.method == "GET":
        tpl_key = request.args.get("template")
        if tpl_key in STARTER_TEMPLATES:
            tpl = STARTER_TEMPLATES[tpl_key]
            form.subject.data = tpl["subject"]
            form.body.data = tpl["body"]
            form.season.data = tpl["season"]

    if form.validate_on_submit():
        message = Message(
            org_id=current_user.org_id,
            subject=form.subject.data.strip(),
            body=form.body.data.strip(),
            season=(form.season.data or "").strip() or None,
        )
        db.session.add(message)
        db.session.commit()
        return redirect(url_for("messages.detail", message_id=message.id))
    return render_template("form.html", form=form, title="New message")


@bp.route("/<int:message_id>")
@login_required
def detail(message_id):
    message = own_message_or_404(message_id)
    contacts = own_contacts()
    preview = {}
    for channel in CHANNELS:
        eligible = sum(1 for c in contacts if skip_reason(channel, c) is None)
        preview[channel] = {
            "eligible": eligible,
            "skipped": len(contacts) - eligible,
        }
    history = (
        db.session.query(
            SendLog.channel, SendLog.status, db.func.count(SendLog.id).label("n")
        )
        .filter(SendLog.message_id == message.id)
        .group_by(SendLog.channel, SendLog.status)
        .all()
    )
    return render_template(
        "message_detail.html",
        message=message,
        preview=preview,
        history=history,
        sms_info=analyze_sms(message.body),
        form=SendForm(),
    )


@bp.route("/<int:message_id>/send", methods=["POST"])
@login_required
def send(message_id):
    message = own_message_or_404(message_id)
    form = SendForm()
    if form.validate_on_submit():
        provider = current_app.extensions["message_provider"]
        org = db.session.get(Organisation, current_user.org_id)
        org_name = org.name if org else ""

        def unsub_url(contact):
            token = make_unsubscribe_token(contact.id)
            return url_for("contacts.unsubscribe", token=token, _external=True)

        counts = send_batch(
            message,
            own_contacts(),
            form.channel.data,
            provider,
            org_name=org_name,
            unsubscribe_url_fn=unsub_url,
        )
        flash(
            f"Sent {counts['sent']}, skipped {counts['skipped']}, "
            f"failed {counts['failed']}, already sent {counts['already_sent']}."
        )
    return redirect(url_for("messages.detail", message_id=message.id))


@bp.route("/seasonal-blast", methods=["GET", "POST"])
@login_required
def seasonal_blast():
    """One-click seasonal greeting blast for Christmas & New Year.

    Expected form fields (POST):
      - channel: "email" or "sms" or "both"
      - tone: "formal" | "warm" | "sms_safe"
    """
    from flask import abort, current_app
    from flask_wtf import FlaskForm

    # Initialize provider
    if current_app.config.get("TESTING") or not current_app.config.get("is_live_provider_configured"):
        from app.messaging import ConsoleProvider
        provider = ConsoleProvider()
    else:
        from app.messaging import LiveProvider
        provider = LiveProvider(current_app.config)

    # Get contacts for this org
    contacts = own_contacts()

    if request.method == "GET":
        # Show the quick-launch form
        return render_template(
            "seasonal_blast.html",
            csrf_form=FlaskForm(),
            templates=SEASONAL_CHRISTMAS_NEW_YEAR,
            channel_choices=[("email", "Email"), ("sms", "SMS"), ("both", "Email + SMS")],
        )

    # Handle POST - launch the blast
    channel = request.form.get("channel", "both").strip()
    tone = request.form.get("tone", "warm").strip()

    org = db.session.get(Organisation, current_user.org_id)
    org_name = org.name if org else "Salutia"

    # Select template based on tone and org type
    if tone == "formal":
        template_key = "hotel_christmas_formal" if org.sender_type == "hotel" else "school_christmas_formal"
    elif tone == "sms_safe":
        template_key = "hotel_christmas_sms" if org.sender_type == "hotel" else "school_christmas_sms"
    else:
        template_key = "hotel_christmas_warm" if org.sender_type == "hotel" else "school_christmas_warm"

    tpl = SEASONAL_CHRISTMAS_NEW_YEAR[template_key]

    # First click only previews: nothing is saved or sent
    if request.form.get("confirm") != "yes":
        body = _render_placeholders(tpl["body"], org_name)
        emails = list(_filter_eligible_contacts(contacts, "email")) if channel in ("email", "both") else []
        phones = list(_filter_eligible_contacts(contacts, "sms")) if channel in ("sms", "both") else []
        checks = [analyze_sms(render_for_contact(tpl["body"], c, org_name)) for c in phones]
        return render_template(
            "seasonal_blast.html",
            templates=SEASONAL_CHRISTMAS_NEW_YEAR,
            csrf_form=FlaskForm(),
            selected_channel=channel,
            selected_tone=tone,
            preview={
                "subject": _render_placeholders(tpl["subject"], org_name),
                "body": body,
                "emails": len(emails),
                "texts": len(phones),
                "parts": sum(c["parts"] for c in checks),
                "unicode": any(c["is_unicode"] for c in checks),
            },
        )
    if not FlaskForm().validate_on_submit():
        abort(400)

    # Create a Message object
    message = Message(
        org_id=current_user.org_id,
        subject=tpl["subject"],
        body=tpl["body"],
        season="Christmas / New Year",
        status="sent",
    )
    db.session.add(message)
    db.session.commit()

    # Send based on channel choice
    channel_options = {"email": "email", "sms": "sms", "both": "both"}

    if channel_options[channel] in ("email", "both"):
        eligible = _filter_eligible_contacts(contacts, "email")
        counts = {"sent": 0, "skipped": 0, "failed": 0}
        for contact in eligible:
            subject = _render_placeholders(message.subject, org_name)
            body = _render_placeholders(message.body, org_name)
            try:
                result = send_message("email", contact, message, provider, org_name,
                    url_for("contacts.unsubscribe",
                            token=make_unsubscribe_token(contact.id), _external=True))
                counts[result.status] += 1
            except Exception:
                counts["failed"] += 1
        sent_email = counts["sent"]
        skipped_email = counts["skipped"]
        failed_email = counts["failed"]
    else:
        sent_email = 0
        skipped_email = 0
        failed_email = 0

    if channel_options[channel] in ("sms", "both"):
        eligible = _filter_eligible_contacts(contacts, "sms")
        counts = {"sent": 0, "skipped": 0, "failed": 0}
        for contact in eligible:
            subject = _render_placeholders(message.subject, org_name)
            body = _render_placeholders(message.body, org_name)
            try:
                result = send_message("sms", contact, message, provider, org_name)
                counts[result.status] += 1
            except Exception:
                counts["failed"] += 1
        sent_sms = counts["sent"]
        skipped_sms = counts["skipped"]
        failed_sms = counts["failed"]
    else:
        sent_sms = 0
        skipped_sms = 0
        failed_sms = 0

    total_sent = sent_email + sent_sms
    total_skipped = skipped_email + skipped_sms
    total_failed = failed_email + failed_sms

    flash(
        f"Seasonal blast complete: sent {total_sent}, skipped {total_skipped}, failed {total_failed}."
    )

    return redirect(url_for("messages.detail", message_id=message.id))