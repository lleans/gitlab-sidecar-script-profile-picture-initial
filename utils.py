import hashlib


def get_initials(name: str) -> str:
    words = name.strip().split()
    if not words:
        return "?"
    if len(words) == 1:
        return words[0][0].upper()
    return (words[0][0] + words[-1][0]).upper()


def has_custom_avatar(avatar_url: str) -> bool:
    return "/uploads/-/system/user/avatar/" in avatar_url


def pick_color(username: str, palette: list) -> str:
    index = int(hashlib.md5(username.encode()).hexdigest(), 16) % len(palette)
    return palette[index]
