import hmac
import logging
import os
from pathlib import Path

from flask import Flask, jsonify, request

from config_loader import get_env, load_config
from gitlab_client import GitLabClient
from png_gen import generate_png
from utils import get_initials, has_custom_avatar, pick_color

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

_FONT_PATH = str(Path(__file__).parent / "fonts" / "DejaVuSans-Bold.ttf")


def create_app(config: dict, client: GitLabClient) -> Flask:
    app = Flask(__name__)

    @app.route("/hook", methods=["POST"])
    def hook():
        secret = os.environ.get("WEBHOOK_SECRET", "")
        incoming = request.headers.get("X-Gitlab-Token", "")
        if not hmac.compare_digest(incoming, secret):
            return jsonify({"error": "unauthorized"}), 403

        data = request.get_json(silent=True) or {}
        event = data.get("event_name", "")

        if event not in ("user_create", "user_rename"):
            return jsonify({"status": "ignored"}), 200

        user_id = data.get("user_id")
        if not user_id:
            return jsonify({"error": "missing user_id"}), 400

        try:
            user = client.fetch_user(user_id)
            if has_custom_avatar(user.get("avatar_url", "")):
                logging.info("skip user %s (custom avatar)", user_id)
                return jsonify({"status": "skipped"}), 200

            name = user.get("name") or user.get("username", "")
            initials = get_initials(name)
            color = pick_color(user["username"], config["color_palette"])
            font_size = config["font_size_one"] if len(initials) == 1 else config["font_size_two"]
            png = generate_png(initials, color, config["avatar_size"], _FONT_PATH, font_size)
            client.upload_avatar(user_id, png)
            logging.info("uploaded avatar for user %s (%s)", user_id, initials)
            return jsonify({"status": "ok"}), 200

        except Exception as exc:
            logging.error("error processing user %s: %s", user_id, exc)
            return jsonify({"error": "internal error"}), 500

    return app


def main() -> None:
    if not os.environ.get("WEBHOOK_SECRET"):
        raise RuntimeError("WEBHOOK_SECRET is not set — refusing to start with open webhook endpoint")
    config = load_config()
    client = GitLabClient(
        base_url=config["gitlab_url"],
        token=get_env("GITLAB_TOKEN"),
        upload_delay_ms=config.get("upload_delay_ms", 200),
    )
    app = create_app(config, client)
    app.run(host="127.0.0.1", port=config.get("webhook_port", 5123))


if __name__ == "__main__":
    main()
