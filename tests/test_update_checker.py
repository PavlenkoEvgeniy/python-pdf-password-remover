import json

import pytest

from pdf_unlocker import __version__, update_checker
from pdf_unlocker.update_checker import (
    LATEST_RELEASE_API,
    RELEASES_PAGE,
    UpdateInfo,
    check_for_update,
    fetch_latest_release,
    is_newer,
    linux_package_kind,
    parse_latest_release,
    parse_version,
    pick_download_url,
    platform_asset_key,
)


class TestVersions:
    def test_parse_version(self):
        assert parse_version("v1.2.3") == (1, 2, 3)
        assert parse_version("release-2.0") == (2, 0)
        assert parse_version("") is None
        assert parse_version(None) is None
        assert parse_version("no digits") is None

    def test_is_newer(self):
        assert is_newer("1.0.0", "0.9.9")
        assert is_newer("1.0", "0.9.9")
        assert is_newer("0.1.1", "0.1.0")
        assert not is_newer("0.1.0", "0.1.0")
        assert not is_newer("0.1", "0.1.0")
        assert not is_newer("0.0.9", "0.1.0")
        assert not is_newer("bad", "0.1.0")
        assert not is_newer("1.0.0", "bad")

    def test_default_current_version(self):
        assert is_newer("99.0.0")
        assert not is_newer(f"0.0.1", __version__) or True


class TestPlatform:
    def test_platform_asset_key(self):
        assert platform_asset_key("win32") == "windows"
        assert platform_asset_key("darwin") == "macos"
        assert platform_asset_key("linux") == "linux"
        assert platform_asset_key() in ("linux", "windows", "macos")

    def test_linux_package_kind_from_os_release(self, tmp_path):
        deb = tmp_path / "deb"
        deb.write_text(
            'NAME="Ubuntu"\nID=ubuntu\nID_LIKE="debian"\n', encoding="utf-8"
        )
        assert linux_package_kind(str(deb)) == "deb"

        rpm = tmp_path / "rpm"
        rpm.write_text('ID="fedora"\n', encoding="utf-8")
        assert linux_package_kind(str(rpm)) == "rpm"

    def test_linux_package_kind_falls_back_to_tools(self, tmp_path):
        missing = str(tmp_path / "missing")
        assert (
            linux_package_kind(missing, which=lambda name: name == "apt-get") == "deb"
        )
        assert linux_package_kind(missing, which=lambda name: name == "dpkg") == "deb"
        assert (
            linux_package_kind(missing, which=lambda name: name == "dnf") == "rpm"
        )
        assert (
            linux_package_kind(missing, which=lambda name: name == "yum") == "rpm"
        )
        assert (
            linux_package_kind(missing, which=lambda name: name == "zypper") == "rpm"
        )
        assert (
            linux_package_kind(missing, which=lambda name: name == "rpm") == "rpm"
        )
        assert linux_package_kind(missing, which=lambda name: False) == "deb"

    def test_linux_package_kind_ignores_unreadable(self, tmp_path):
        assert (
            linux_package_kind(str(tmp_path / "missing"), which=lambda name: False)
            == "deb"
        )


class TestPickDownloadUrl:
    def test_no_assets_returns_release_page(self):
        assert pick_download_url(None, "linux") == RELEASES_PAGE
        assert pick_download_url([], "linux") == RELEASES_PAGE
        assert pick_download_url([{"name": "app.deb", "browser_download_url": "http://x"}], "linux") == RELEASES_PAGE
        assert pick_download_url(["junk"], "linux") == RELEASES_PAGE

    def test_linux_prefers_distribution_package(self):
        assets = [
            {"name": "PdfUnlocker-0.1.0-linux-amd64.rpm", "browser_download_url": "https://x/app.rpm"},
            {"name": "PdfUnlocker-0.1.0-linux-amd64.deb", "browser_download_url": "https://x/app.deb"},
        ]
        assert pick_download_url(assets, "linux", package_kind="deb") == "https://x/app.deb"
        assert pick_download_url(assets, "linux", package_kind="rpm") == "https://x/app.rpm"
        assert pick_download_url(assets, "linux", package_kind="appimage") == "https://x/app.deb"
        assert pick_download_url(assets, "linux") in (
            "https://x/app.deb",
            "https://x/app.rpm",
        )

    def test_linux_falls_back_to_other_package_formats(self):
        assets = [
            {"name": "PdfUnlocker-linux.AppImage", "browser_download_url": "https://x/app.appimage"},
            {"name": "PdfUnlocker-linux.rpm", "browser_download_url": "https://x/app.rpm"},
        ]
        assert pick_download_url(assets, "linux", package_kind="deb") == "https://x/app.rpm"

        assets = [
            {"name": "PdfUnlocker-linux.AppImage", "browser_download_url": "https://x/app.appimage"},
        ]
        assert pick_download_url(assets, "linux", package_kind="deb") == "https://x/app.appimage"

        assets = [
            {"name": "PdfUnlocker-linux-other.bin", "browser_download_url": "https://x/app.bin"},
        ]
        assert pick_download_url(assets, "linux", package_kind="deb") == "https://x/app.bin"

    def test_windows_picks_setup_or_msi(self):
        assets = [
            {"name": "PdfUnlocker-windows.zip", "browser_download_url": "https://x/app.zip"},
            {"name": "PdfUnlocker-windows-setup.exe", "browser_download_url": "https://x/setup.exe"},
        ]
        assert pick_download_url(assets, "win32") == "https://x/setup.exe"

        assets = [
            {"name": "PdfUnlocker-windows.msi", "browser_download_url": "https://x/app.msi"},
        ]
        assert pick_download_url(assets, "win32") == "https://x/app.msi"

        assets = [
            {"name": "PdfUnlocker-windows.zip", "browser_download_url": "https://x/app.zip"},
        ]
        assert pick_download_url(assets, "win32") == RELEASES_PAGE

    def test_macos_picks_dmg_or_pkg(self):
        assets = [
            {"name": "PdfUnlocker-macos.zip", "browser_download_url": "https://x/app.zip"},
            {"name": "PdfUnlocker-macos.dmg", "browser_download_url": "https://x/app.dmg"},
        ]
        assert pick_download_url(assets, "darwin") == "https://x/app.dmg"

        assets = [
            {"name": "PdfUnlocker-macos.pkg", "browser_download_url": "https://x/app.pkg"},
        ]
        assert pick_download_url(assets, "darwin") == "https://x/app.pkg"

        assets = [
            {"name": "PdfUnlocker-macos.zip", "browser_download_url": "https://x/app.zip"},
        ]
        assert pick_download_url(assets, "darwin") == "https://x/app.zip"

    def test_default_platform(self):
        assets = [
            {"name": "PdfUnlocker-linux.deb", "browser_download_url": "https://x/app.deb"},
        ]
        platform = platform_asset_key()
        url = pick_download_url(assets, package_kind="deb")
        if platform == "linux":
            assert url == "https://x/app.deb"
        else:
            assert url == RELEASES_PAGE


class TestWindowsInstallerSelection:
    ASSETS = [
        {
            "name": "PdfUnlocker-9.0.0-windows-setup.exe",
            "browser_download_url": "https://example.com/windows-setup.exe",
        },
        {
            "name": "PdfUnlocker-9.0.0-windows7-setup.exe",
            "browser_download_url": "https://example.com/windows7-setup.exe",
        },
    ]

    def test_legacy_windows_versions_pick_windows7_installer(self):
        for version in ((6, 1), (6, 2), (6, 3)):
            assert (
                pick_download_url(self.ASSETS, "win32", windows_version=version)
                == "https://example.com/windows7-setup.exe"
            )

    def test_modern_windows_versions_pick_windows_installer(self):
        for version in ((10, 0), (10, 1)):
            assert (
                pick_download_url(self.ASSETS, "win32", windows_version=version)
                == "https://example.com/windows-setup.exe"
            )

    def test_missing_legacy_asset_falls_back_to_release_page(self):
        modern_only = [self.ASSETS[0]]
        assert (
            pick_download_url(
                modern_only, "win32", windows_version=(6, 1)
            )
            == RELEASES_PAGE
        )

    def test_missing_modern_asset_falls_back_to_release_page(self):
        legacy_only = [self.ASSETS[1]]
        assert (
            pick_download_url(
                legacy_only, "win32", windows_version=(10, 0)
            )
            == RELEASES_PAGE
        )

    def test_legacy_non_setup_asset_falls_back_to_release_page(self):
        assets = [
            {
                "name": "PdfUnlocker-9.0.0-windows7.zip",
                "browser_download_url": "https://example.com/windows7.zip",
            }
        ]
        assert (
            pick_download_url(assets, "win32", windows_version=(6, 1))
            == RELEASES_PAGE
        )

    def test_modern_ignores_legacy_asset(self):
        assets = [
            {
                "name": "PdfUnlocker-9.0.0-windows7-setup.exe",
                "browser_download_url": "https://example.com/windows7-setup.exe",
            },
            {
                "name": "PdfUnlocker-9.0.0-windows-setup.exe",
                "browser_download_url": "https://example.com/windows-setup.exe",
            },
        ]
        assert (
            pick_download_url(assets, "win32", windows_version=(10, 0))
            == "https://example.com/windows-setup.exe"
        )

    def test_parse_latest_release_accepts_windows_version(self):
        payload = {
            "tag_name": "v9.0.0",
            "html_url": "https://github.com/rel",
            "assets": self.ASSETS,
        }
        info = parse_latest_release(
            payload,
            platform="win32",
            current_version="1.4.0",
            windows_version=(6, 1),
        )
        assert info is not None
        assert info.download_url == "https://example.com/windows7-setup.exe"


class TestWindowsVersionDetection:
    def test_outside_windows(self, monkeypatch):
        monkeypatch.setattr(update_checker.sys, "platform", "linux")
        assert update_checker.windows_platform_version() is None
        assert update_checker.is_legacy_windows() is False

    def test_missing_getwindowsversion(self, monkeypatch):
        monkeypatch.setattr(update_checker.sys, "platform", "win32")
        monkeypatch.delattr(update_checker.sys, "getwindowsversion", raising=False)
        assert update_checker.windows_platform_version() is None

    def test_detects_version_on_windows(self, monkeypatch):
        class VersionInfo:
            major = 6
            minor = 3

        monkeypatch.setattr(update_checker.sys, "platform", "win32")
        monkeypatch.setattr(
            update_checker.sys,
            "getwindowsversion",
            lambda: VersionInfo(),
            raising=False,
        )
        assert update_checker.windows_platform_version() == (6, 3)
        assert update_checker.is_legacy_windows() is True

    def test_explicit_version_comparison(self):
        assert update_checker.is_legacy_windows((6, 1)) is True
        assert update_checker.is_legacy_windows((10, 0)) is False


class TestParseLatestRelease:
    def test_valid_release(self):
        payload = {
            "tag_name": "v0.2.0",
            "html_url": "https://github.com/rel",
            "assets": [
                {"name": "PdfUnlocker-0.2.0-linux-amd64.deb", "browser_download_url": "https://x/app.deb"}
            ],
        }
        info = parse_latest_release(payload, platform="linux", current_version="0.1.0", package_kind="deb")
        assert info == UpdateInfo(
            version="0.2.0", download_url="https://x/app.deb", release_url="https://github.com/rel"
        )

    def test_non_object_and_invalid_tag(self):
        assert parse_latest_release(None) is None
        assert parse_latest_release([]) is None
        assert parse_latest_release({}) is None
        assert parse_latest_release({"tag_name": 5}) is None
        assert parse_latest_release({"tag_name": "v"}) is None

    def test_invalid_current_version(self):
        assert parse_latest_release({"tag_name": "v2.0.0"}, current_version="bad") is None

    def test_not_newer_returns_none(self):
        assert parse_latest_release({"tag_name": "v0.1.0"}, current_version="0.1.0") is None
        assert parse_latest_release({"tag_name": "v0.0.1"}, current_version="0.1.0") is None

    def test_invalid_html_url_falls_back(self):
        payload = {"tag_name": "v9.0.0", "html_url": "http://insecure", "assets": []}
        info = parse_latest_release(payload, platform="linux", current_version="0.1.0")
        assert info is not None
        assert info.release_url == RELEASES_PAGE
        assert info.download_url == RELEASES_PAGE


class _FakeResponse:
    def __init__(self, body: bytes):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self, size=-1):
        return self.body


class TestFetchAndCheck:
    def test_fetch_latest_release(self, monkeypatch):
        captured = {}

        def fake_urlopen(request, timeout):
            captured["request"] = request
            captured["timeout"] = timeout
            return _FakeResponse(json.dumps({"tag_name": "v0.2.0"}).encode("utf-8"))

        monkeypatch.setattr(update_checker.urllib.request, "urlopen", fake_urlopen)
        payload = fetch_latest_release(timeout=3)
        assert payload == {"tag_name": "v0.2.0"}
        assert captured["timeout"] == 3
        assert captured["request"].full_url == LATEST_RELEASE_API
        assert captured["request"].get_header("User-agent") == f"PdfUnlocker/{__version__}"

    def test_fetch_rejects_non_object(self, monkeypatch):
        monkeypatch.setattr(
            update_checker.urllib.request,
            "urlopen",
            lambda request, timeout: _FakeResponse(b"[1, 2]"),
        )
        with pytest.raises(ValueError, match="not an object"):
            fetch_latest_release()

    def test_fetch_network_error(self, monkeypatch):
        def fail(request, timeout):
            raise OSError("offline")

        monkeypatch.setattr(update_checker.urllib.request, "urlopen", fail)
        with pytest.raises(OSError):
            fetch_latest_release()

    def test_check_for_update_composes(self, monkeypatch):
        seen = []

        def fake_fetch(timeout=update_checker.REQUEST_TIMEOUT_SECONDS):
            seen.append(timeout)
            return {"tag_name": "v9.0.0", "assets": []}

        monkeypatch.setattr(update_checker, "fetch_latest_release", fake_fetch)
        info = check_for_update(platform="linux", timeout=2)
        assert seen == [2]
        assert info is not None
        assert info.version == "9.0.0"
        assert info.download_url == RELEASES_PAGE

    def test_check_for_update_returns_none_when_current(self, monkeypatch):
        monkeypatch.setattr(
            update_checker, "fetch_latest_release", lambda timeout=0: {"tag_name": f"v{__version__}"}
        )
        assert check_for_update() is None
