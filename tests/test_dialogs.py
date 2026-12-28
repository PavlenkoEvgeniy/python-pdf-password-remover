import tkinter as tk

from pdf_unlocker import __author__, __email__, __version__
from pdf_unlocker import dialogs as dialogs_module
from pdf_unlocker.config import config
from pdf_unlocker.dialogs import AboutDialog, MessageDialog, PasswordDialog, UpdateDialog
from pdf_unlocker.i18n import tr
from pdf_unlocker.update_checker import UpdateInfo


def _texts(widget):
    values = []
    try:
        text = widget.cget("text")
        if text:
            values.append(str(text))
    except tk.TclError:
        pass
    for child in widget.winfo_children():
        values.extend(_texts(child))
    return values


def test_about_dialog_content_and_close(tk_root):
    dialog = AboutDialog(tk_root)
    tk_root.update_idletasks()
    assert dialog.window.title() == tr("about.title", name=config.name)
    texts = " | ".join(_texts(dialog.window))
    assert config.name in texts
    assert tr("about.version", version=__version__) in texts
    assert "License: MIT" in texts
    assert __author__ in texts
    assert __email__ in texts
    assert tr("about.description") in texts
    dialog.close_button.invoke()
    tk_root.update_idletasks()
    assert not dialog.window.winfo_exists()


def test_about_dialog_without_icon(tk_root, monkeypatch):
    monkeypatch.setattr(dialogs_module, "load_about_icon", lambda master, size: None)
    dialog = AboutDialog(tk_root)
    tk_root.update_idletasks()
    assert dialog.window.winfo_exists()
    dialog.window.destroy()
    tk_root.update_idletasks()
    assert not dialog.window.winfo_exists()


def test_password_dialog_accepts_typed_value(tk_root):
    dialog = PasswordDialog(tk_root, "secret.pdf")
    tk_root.update_idletasks()
    assert dialog.window.title() == tr("password.title")
    texts = " | ".join(_texts(dialog.window))
    assert "secret.pdf" in texts
    assert tr("password.label") in texts
    dialog.password_var.set("s3cret")
    dialog.window.after(0, dialog.ok_button.invoke)
    assert dialog.ask() == "s3cret"
    assert not dialog.window.winfo_exists()


def test_password_dialog_empty_value_and_cancel(tk_root):
    dialog = PasswordDialog(tk_root, "secret.pdf")
    tk_root.update_idletasks()
    dialog.password_var.set("")
    dialog.window.after(0, dialog.ok_button.invoke)
    assert dialog.ask() is None

    dialog = PasswordDialog(tk_root, "secret.pdf")
    tk_root.update_idletasks()
    dialog.password_var.set("typed")
    dialog.window.after(0, dialog.cancel_button.invoke)
    assert dialog.ask() is None
    assert dialog.result is None


def test_password_dialog_escape_closes_without_result(tk_root):
    dialog = PasswordDialog(tk_root, "secret.pdf")
    tk_root.update_idletasks()
    dialog.password_var.set("typed")
    dialog._cancel()
    tk_root.update_idletasks()
    assert dialog.result is None
    assert not dialog.window.winfo_exists()


def test_update_dialog_downloads_https(tk_root, monkeypatch):
    opened = []
    monkeypatch.setattr(
        dialogs_module, "open_url", lambda url: opened.append(url) or True
    )
    info = UpdateInfo(
        version="0.2.0",
        download_url="https://example.test/setup.exe",
        release_url="https://github.com/release",
    )
    dialog = UpdateDialog(tk_root, info)
    tk_root.update_idletasks()
    assert dialog.window.title() == tr("dialog.update.title")
    texts = " | ".join(_texts(dialog.window))
    assert "0.2.0" in texts
    assert __version__ in texts
    assert "https://example.test/setup.exe" in texts
    dialog.download_button.invoke()
    assert opened == ["https://example.test/setup.exe"]
    tk_root.update_idletasks()
    assert not dialog.window.winfo_exists()


def test_update_dialog_falls_back_to_release_url_and_logs_failure(tk_root, monkeypatch):
    opened = []
    monkeypatch.setattr(
        dialogs_module, "open_url", lambda url: opened.append(url) or False
    )
    info = UpdateInfo(
        version="0.2.0",
        download_url="http://insecure.test/setup.exe",
        release_url="https://github.com/release",
    )
    dialog = UpdateDialog(tk_root, info)
    tk_root.update_idletasks()
    dialog.download_button.invoke()
    assert opened == ["https://github.com/release"]
    tk_root.update_idletasks()
    assert not dialog.window.winfo_exists()


def test_message_dialog_levels(tk_root):
    for method in (
        MessageDialog.show_error,
        MessageDialog.show_warning,
        MessageDialog.show_info,
    ):
        dialog = method("Title", "Message body", tk_root)
        tk_root.update_idletasks()
        assert dialog.window.title() == "Title"
        assert "Message body" in _texts(dialog.window)
        dialog.ok_button.invoke()
        tk_root.update_idletasks()
        assert not dialog.window.winfo_exists()
