import argparse
from pathlib import Path

from config_loader import get_env, load_config
from gitlab_client import GitLabClient
from png_gen import generate_png
from utils import get_initials, has_custom_avatar, pick_color

_FONT_PATH = str(Path(__file__).parent / "fonts" / "DejaVuSans-Bold.ttf")


def _process_user(
    client: GitLabClient,
    user: dict,
    config: dict,
    force: bool = False,
) -> bool:
    avatar_url = user.get("avatar_url", "")
    if not force and has_custom_avatar(avatar_url):
        print(f"  skip  {user['username']} (custom avatar)")
        return False

    name = user.get("name") or user.get("username", "")
    initials = get_initials(name)
    color = pick_color(user["username"], config["color_palette"])
    font_size = config["font_size_one"] if len(initials) == 1 else config["font_size_two"]
    png = generate_png(initials, color, config["avatar_size"], _FONT_PATH, font_size)
    client.upload_avatar(user["id"], png)
    print(f"  done  {user['username']} ({initials})")
    return True


def run_bulk(client: GitLabClient, config: dict) -> None:
    users = client.fetch_all_users()
    processed = sum(_process_user(client, u, config) for u in users)
    print(f"\nDone. {processed}/{len(users)} users updated.")


def run_user(
    client: GitLabClient,
    user_id: int,
    config: dict,
    force: bool = False,
) -> None:
    user = client.fetch_user(user_id)
    _process_user(client, user, config, force=force)


def _make_client(config: dict) -> GitLabClient:
    return GitLabClient(
        base_url=config["gitlab_url"],
        token=get_env("GITLAB_TOKEN"),
        upload_delay_ms=config.get("upload_delay_ms", 200),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate and upload initials avatars to GitLab")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--bulk", action="store_true",
                       help="Process all users with default avatars")
    group.add_argument("--user", type=int, metavar="USER_ID",
                       help="Process one user (skips custom avatars)")
    group.add_argument("--force-user", type=int, metavar="USER_ID", dest="force_user",
                       help="Force-regenerate avatar for one user regardless of current state")
    args = parser.parse_args()

    config = load_config()
    client = _make_client(config)

    if args.bulk:
        run_bulk(client, config)
    elif args.user:
        run_user(client, args.user, config)
    elif args.force_user:
        run_user(client, args.force_user, config, force=True)


if __name__ == "__main__":
    main()
