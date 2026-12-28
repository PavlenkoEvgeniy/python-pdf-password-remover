#!/usr/bin/env bash
# Build the Debian and RPM installers from a PyInstaller one-file binary.
#
# Usage: build_packages.sh <version> <pyinstaller-binary> <output-dir>
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <version> <pyinstaller-binary> <output-dir>" >&2
  exit 2
fi

version=$1
binary=$2
outdir=$3
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT

mkdir -p "$outdir"
architecture=$(dpkg --print-architecture)

# --- Debian package ---------------------------------------------------------
debroot="$workdir/deb"
install -Dm755 "$binary" "$debroot/usr/bin/pdf-unlocker"
install -Dm644 "$repo_root/packaging/linux/pdf-unlocker.desktop" \
  "$debroot/usr/share/applications/pdf-unlocker.desktop"
install -Dm644 "$repo_root/packaging/linux/pdf-unlocker.png" \
  "$debroot/usr/share/icons/hicolor/256x256/apps/pdf-unlocker.png"

mkdir -p "$debroot/DEBIAN"
installed_size=$(du -sk "$debroot" | cut -f1)
cat > "$debroot/DEBIAN/control" <<EOCONTROL
Package: pdf-unlocker
Version: $version
Section: office
Priority: optional
Architecture: $architecture
Maintainer: Pavlenko Evgeniy <pavlenkoevgeniy85@gmail.com>
Installed-Size: $installed_size
Depends: libc6
Description: Remove passwords from PDF files
 PDF Unlocker decrypts password-protected PDF files with a password supplied
 by the user and saves unencrypted copies to the chosen output folder.
 Passwords are never cracked or stored. It is a self-contained PyInstaller build.
EOCONTROL
chmod 0644 "$debroot/DEBIAN/control"
dpkg-deb --build --root-owner-group "$debroot" \
  "$outdir/PdfUnlocker-$version-linux-$architecture.deb"

# --- RPM package ------------------------------------------------------------
topdir="$workdir/rpm"
mkdir -p "$topdir/BUILD" "$topdir/RPMS" "$topdir/SOURCES" \
  "$topdir/SPECS" "$topdir/SRPMS"
cp "$binary" "$topdir/SOURCES/PdfUnlocker"
cp "$repo_root/packaging/linux/pdf-unlocker.desktop" "$topdir/SOURCES/"
cp "$repo_root/packaging/linux/pdf-unlocker.png" "$topdir/SOURCES/"
sed "s/@VERSION@/$version/g" "$repo_root/packaging/linux/pdf-unlocker.spec" \
  > "$topdir/SPECS/pdf-unlocker.spec"
rpmbuild --define "_topdir $topdir" -bb "$topdir/SPECS/pdf-unlocker.spec"

rpm_path=$(find "$topdir/RPMS" -name '*.rpm' -print -quit)
cp "$rpm_path" "$outdir/PdfUnlocker-$version-linux-$(uname -m).rpm"

echo "Packages written to $outdir:"
ls -1 "$outdir"
