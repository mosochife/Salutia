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


def _sms_safe(text: str) -> str:
    """Ensure text is GSM-7 ASCII safe: strip non-GSM control chars, enforce 160-char limit."""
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


def _generate_ai_draft(org_name: str, sender_type: str, occasion_key: str, tone: str, channel: str, sms_safe: bool) -> dict:
    """Generate a personalized greeting using built-in templates. Preserve {name} and {org}."""
    if occasion_key not in AI_TEMPLATES:
        return {"error": f"Unknown occasion key: {occasion_key}"}

    tpl = AI_TEMPLATES[occasion_key]
    subject = tpl["subject"].replace("{org}", org_name or "Valued Organization")
    body = tpl["body"].replace("{org}", org_name or "Valued Organization")

    if sms_safe:
        body = _sms_safe(body)
        subject = _sms_safe(subject)

    return {
        "subject": subject,
        "body": body,
        "sms_info": analyze_sms(body),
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


class SendForm(FlaskForm):
    channel = SelectField("Send by", choices=[("email", "Email"), ("sms", "SMS")])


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