import base64

import pytest

from zero_harness import images, windows


def test_images_are_sent_unchanged_without_sips(tmp_path, monkeypatch):
    monkeypatch.setattr(images.shutil, "which", lambda name: None)
    png = tmp_path / "shot.png"
    png.write_bytes(b"\x89PNG fake")
    url = images.content(str(png))["image_url"]
    assert url == "data:image/png;base64," + base64.b64encode(b"\x89PNG fake").decode()
    heic = tmp_path / "photo.heic"
    heic.write_bytes(b"x")
    with pytest.raises(ValueError, match="HEIC"):
        images.content(str(heic))


def test_open_window(monkeypatch):
    opened = []
    monkeypatch.setattr(windows.subprocess, "Popen", lambda argv, **kwargs: opened.append(argv))
    for name in ("TMUX", "DISPLAY", "WAYLAND_DISPLAY"):
        monkeypatch.delenv(name, raising=False)
    assert not windows.open_window("zero")  # no tmux, no desktop: the caller prints the command

    monkeypatch.setenv("TMUX", "/tmp/tmux-1/default,1,0")
    assert windows.open_window("zero")
    assert opened[-1] == ["tmux", "new-window", "zero"]

    monkeypatch.delenv("TMUX")
    monkeypatch.setenv("DISPLAY", ":0")
    monkeypatch.setattr(windows.shutil, "which", lambda name: name == "gnome-terminal")
    assert windows.open_window("zero")
    assert opened[-1] == ["gnome-terminal", "--", "sh", "-c", "zero"]
