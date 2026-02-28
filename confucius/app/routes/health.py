"""Health check route."""
from flask import Blueprint, jsonify
import config

bp = Blueprint('health', __name__)

@bp.route("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "message": "Confucius is running",
        "ha_api_connected": config.is_ha_connected(),
        "ai_connected": config.is_ai_connected(),
        "ai_provider": config.AI_PROVIDER,
        "ai_provider_name": config.get_provider_name()
    })
