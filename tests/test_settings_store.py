import json

import pytest

from pdf_unlocker import settings_store
from pdf_unlocker.settings_store import (
    Settings,
    SettingsStore,
    default_settings_path,
)


def test_default_settings_path_per_platform(tmp_path):
    home = tmp_path / "home"
    assert default_settings_path(
        "linux", {"XDG_CONFIG_HOME": str(tmp_path / "xdg")}, home
    ) == (tmp_path / "xdg" / "pdf-unlocker" / "settings.json")
    assert default_settings_path("linux", {}, home) == (
        home / ".config" / "pdf-unlocker" / "settings.json"
    )
    assert default_settings_path(
        "win32", {"APPDATA": str(tmp_path / "appdata")}, home
    ) == (tmp_path / "appdata" / "pdf-unlocker" / "settings.json")
    assert default_settings_path("win32", {}, home) == (
        home / "AppData" / "Roaming" / "pdf-unlocker" / "settings.json"
    )
    assert default_settings_path("darwin", {}, home) == (
        home / "Library" / "Application Support" / "pdf-unlocker" / "settings.json"
    )
    assert default_settings_path().name == "settings.json"


def test_load_defaults_when_missing(tmp_path):
    store = SettingsStore(tmp_path / "missing.json")
    assert store.path == tmp_path / "missing.json"
    assert store.load() == Settings(language=None, check_updates=True, output_dir=None)


def test_load_handles_corrupt_and_non_object(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    assert SettingsStore(bad).load() == Settings()

    array = tmp_path / "array.json"
    array.write_text("[]", encoding="utf-8")
    assert SettingsStore(array).load() == Settings()


def test_load_validates_fields(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps(
            {
                "language": "ru",
                "check_updates": False,
                "output_dir": "  /tmp/results  ",
                "version": 1,
            }
        ),
        encoding="utf-8",
    )
    assert SettingsStore(path).load() == Settings(
        language="ru", check_updates=False, output_dir="/tmp/results"
    )

    path.write_text(
        json.dumps(
            {
                "language": "de",
                "check_updates": "no",
                "output_dir": "   ",
            }
        ),
        encoding="utf-8",
    )
    assert SettingsStore(path).load() == Settings()

    path.write_text(
        json.dumps(
            {
                "language": 5,
                "check_updates": 0,
                "output_dir": 42,
            }
        ),
        encoding="utf-8",
    )
    assert SettingsStore(path).load() == Settings(
        language=None, check_updates=True, output_dir=None
    )


def test_save_and_round_trip_stores_no_passwords(tmp_path):
    path = tmp_path / "sub" / "settings.json"
    store = SettingsStore(path)
    settings = Settings(
        language="ru",
        check_updates=False,
        output_dir="/tmp/results",
    )
    store.save(settings)
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload == {
        "version": 1,
        "language": "ru",
        "check_updates": False,
        "output_dir": "/tmp/results",
    }
    assert "password" not in path.read_text(encoding="utf-8").lower()
    assert store.load() == settings
    assert list(path.parent.iterdir()) == [path]


def test_save_cleans_up_temp_file_on_replace_failure(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"

    def fail_replace(src, dst):
        raise OSError("replace failed")

    monkeypatch.setattr(settings_store.os, "replace", fail_replace)
    with pytest.raises(OSError, match="replace failed"):
        SettingsStore(path).save(Settings())
    assert list(tmp_path.iterdir()) == []


def test_save_ignores_unlink_failure_on_cleanup(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"

    def fail_replace(src, dst):
        raise OSError("replace failed")

    def fail_unlink(src):
        raise OSError("unlink failed")

    monkeypatch.setattr(settings_store.os, "replace", fail_replace)
    monkeypatch.setattr(settings_store.os, "unlink", fail_unlink)
    with pytest.raises(OSError, match="replace failed"):
        SettingsStore(path).save(Settings())
