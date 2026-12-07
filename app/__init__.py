from flask import Flask, redirect, render_template, url_for, request, jsonify
from flask_login import LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy

from config import Config
from rag_engine import ask_idoma_tutor, IdomaRAGEngine

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


@login_manager.user_loader
def load_user(user_id):
    from app.models import User

    return db.session.get(User, int(user_id))


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    login_manager.init_app(app)

    from app import models  # noqa: F401
    from app.auth import bp as auth_bp
    from app.compose import bp as messages_bp
    from app.contacts import bp as contacts_bp
    from app.messaging import ConsoleProvider, LiveProvider

    if app.config.get("TESTING") or not app.config.get("is_live_provider_configured"):
        app.extensions["message_provider"] = ConsoleProvider()
    else:
        app.extensions["message_provider"] = LiveProvider(app.config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(contacts_bp)
    app.register_blueprint(messages_bp)

    with app.app_context():
        db.create_all()

    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return redirect(url_for("auth.dashboard"))
        return render_template("home.html")

    # -- Semantic search & RAG tutor API endpoints --

    @app.route("/api/semantic-search", methods=["GET"])
    def api_semantic_search():
        """Semantic search over Idoma homographs."""
        query = request.args.get("query", "")
        k = int(request.args.get("k", "5"))

        if not query:
            return jsonify({"error": "Missing 'query' parameter"}), 400

        engine = IdomaRAGEngine(use_sentence_transformers=False)
        result = engine.query(query=query, k=k, return_scores=True, return_homograph_siblings=True)

        return jsonify({
            "query": query,
            "method": result.get("method", "tfidf"),
            "results": result.get("results", []),
            "scores": result.get("scores", []),
            "homograph_siblings": result.get("homograph_siblings", {}),
        })

    @app.route("/api/rag-tutor", methods=["GET"])
    def api_rag_tutor():
        """Grounded RAG tutor for Idoma language learners."""
        query = request.args.get("query", "")

        if not query:
            return jsonify({"error": "Missing 'query' parameter"}), 400

        result = ask_idoma_tutor(query=query, k=3, use_llm=False)

        return jsonify({
            "query": query,
            "answer": result.get("answer", ""),
            "source_cards": result.get("source_cards", []),
            "homograph_disambiguation": result.get("homograph_disambiguation", []),
            "refusal_note": result.get("refusal_note", ""),
            "method": result.get("method", "tfidf"),
        })

    @app.route("/api/health", methods=["GET"])
    def api_health():
        """Health check endpoint."""
        return jsonify({
            "status": "ok",
            "dataset_entries": 130,
            "spelling_groups": 45,
            "fallback_method": "tfidf",
        })

    return app
