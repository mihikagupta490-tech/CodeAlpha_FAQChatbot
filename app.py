"""Flask application for the College FAQ Chatbot."""

from pathlib import Path

from flask import Flask, jsonify, render_template, request

from chatbot.nlp_engine import FAQChatbot
from config import Config


def create_app(config_object: type | None = None) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object or Config)

    faq_path = Path(app.config["FAQ_DATA_PATH"])
    threshold = float(app.config["SIMILARITY_THRESHOLD"])
    app.chatbot = FAQChatbot(faq_path, threshold)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({
                "success": False,
                "error": "Invalid JSON. Send a JSON object with a 'question' field.",
            }), 400

        if not isinstance(payload, dict):
            return jsonify({
                "success": False,
                "error": "Invalid JSON body. Expected a JSON object.",
            }), 400

        question = payload.get("question")
        if question is None:
            return jsonify({
                "success": False,
                "error": "Missing required 'question' field.",
            }), 400

        if not isinstance(question, str) or not question.strip():
            return jsonify({
                "success": False,
                "error": "Question cannot be empty.",
            }), 400

        if len(question.strip()) > 500:
            return jsonify({
                "success": False,
                "error": "Question is too long. Please keep it under 500 characters.",
            }), 400

        try:
            return jsonify(app.chatbot.find_answer(question.strip()))
        except Exception:
            app.logger.exception("Unexpected error while processing a chatbot question")
            return jsonify({
                "success": False,
                "error": "The chatbot encountered an unexpected error. Please try again.",
            }), 500

    @app.get("/api/faqs")
    def faqs():
        try:
            return jsonify({
                "success": True,
                "count": len(app.chatbot.get_faqs()),
                "faqs": app.chatbot.get_faqs(),
            })
        except Exception:
            app.logger.exception("Unexpected error while loading FAQs")
            return jsonify({"success": False, "error": "Unable to load FAQs."}), 500

    @app.get("/api/categories")
    def categories():
        try:
            values = app.chatbot.get_categories()
            return jsonify({"success": True, "count": len(values), "categories": values})
        except Exception:
            app.logger.exception("Unexpected error while loading categories")
            return jsonify({"success": False, "error": "Unable to load categories."}), 500

    @app.get("/api/health")
    def health():
        return jsonify({
            "success": True,
            "status": "healthy",
            "faq_count": len(app.chatbot.get_faqs()),
            "category_count": len(app.chatbot.get_categories()),
            "similarity_threshold": app.chatbot.threshold,
        })

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"success": False, "error": "Endpoint not found."}), 404

    @app.errorhandler(500)
    def internal_error(_error):
        return jsonify({"success": False, "error": "Internal server error."}), 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=app.config["HOST"], port=app.config["PORT"], debug=app.config["DEBUG"])
