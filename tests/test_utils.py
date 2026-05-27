from utils import get_initials, has_custom_avatar, pick_color


def test_two_word_name():
    assert get_initials("Avery Lee") == "AL"


def test_two_word_name_js():
    assert get_initials("Jordan Smith") == "JS"


def test_single_word():
    assert get_initials("John") == "J"


def test_three_words_uses_first_and_last():
    assert get_initials("Mary Anne Clark") == "MC"


def test_strips_whitespace():
    assert get_initials("  Avery Lee  ") == "AL"


def test_lowercase_input_returns_uppercase():
    assert get_initials("avery lee") == "AL"


def test_has_custom_avatar_upload_path():
    url = "https://gitlab.example.com/uploads/-/system/user/avatar/42/photo.jpg"
    assert has_custom_avatar(url) is True


def test_has_custom_avatar_gravatar_is_false():
    url = "https://secure.gravatar.com/avatar/abc123?s=80&d=identicon"
    assert has_custom_avatar(url) is False


def test_has_custom_avatar_assets_is_false():
    url = "https://gitlab.example.com/assets/no_avatar-xxxx.png"
    assert has_custom_avatar(url) is False


def test_has_custom_avatar_empty_string_is_false():
    assert has_custom_avatar("") is False


def test_pick_color_is_consistent():
    palette = ["#111111", "#222222", "#333333"]
    assert pick_color("john", palette) == pick_color("john", palette)


def test_pick_color_returns_palette_member():
    palette = ["#111111", "#222222", "#333333"]
    assert pick_color("john", palette) in palette


def test_pick_color_different_users_differ():
    palette = ["#AA0000", "#00AA00", "#0000AA", "#AA00AA", "#AAAA00"]
    colors = {pick_color(u, palette) for u in ["alice", "bob", "carol", "dave", "eve"]}
    assert len(colors) > 1
