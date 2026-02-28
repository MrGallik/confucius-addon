#!/usr/bin/env python3
"""Main application entry point for Confucius."""
from gevent import monkey
monkey.patch_all()

from flask import Flask, send_from_directory
import logging

# Initialize configuration and services
import config

# Import route blueprints
from routes import health, sessions, commands

logger = logging.getLogger(__name__)

# Initialize all services
config.init_all()

# Create Flask app
app = Flask(__name__, static_folder='static', static_url_path='')

# Register blueprints
app.register_blueprint(health.bp)
app.register_blueprint(sessions.bp)
app.register_blueprint(commands.bp)

# Static files route
@app.route("/")
def index():
    """Serve the main UI."""
    return send_from_directory('static', 'index.html')

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("Confucius - AI Assistant for Home Assistant")
    logger.info("=" * 60)
    logger.info(f"📡 Home Assistant API: {config.HA_API_BASE}")
    logger.info(f"🤖 AI Provider: {config.get_provider_name() or 'Not configured'}")
    logger.info(f"💾 Conversation storage: /data/conversations/")
    logger.info(f"🔧 REST Client: {'Initialized' if config.get_rest_client() else 'Disabled'}")
    logger.info(f"⚙️  Tool Executor: {'Initialized' if config.get_tool_executor() else 'Disabled'}")
    logger.info("=" * 60)
    logger.info("🚀 Starting gevent WSGI server on 0.0.0.0:8099...")

    # Use gevent's WSGI server for proper streaming support
    from gevent.pywsgi import WSGIServer
    # Disable access logging (log=None) to reduce verbosity
    http_server = WSGIServer(('0.0.0.0', 8099), app, log=None, error_log=None)
    http_server.serve_forever()
