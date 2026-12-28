Name:           pdf-unlocker
Version:        @VERSION@
Release:        1
Summary:        Remove passwords from PDF files
License:        MIT
URL:            https://github.com/PavlenkoEvgeniy/python-pdf-password-remover
BuildArch:      %{_arch}

# The PyInstaller one-file payload follows the ELF image; stripping it could
# damage the archive, so skip the post-install strip and byte-compile steps.
%global __os_install_post %{nil}

%description
PDF Unlocker decrypts password-protected PDF files with a password supplied by
the user and saves unencrypted copies to the chosen output folder.
Passwords are never cracked or stored. The application is a self-contained
PyInstaller build.

%install
install -Dm755 %{_sourcedir}/PdfUnlocker %{buildroot}%{_bindir}/pdf-unlocker
install -Dm644 %{_sourcedir}/pdf-unlocker.desktop %{buildroot}%{_datadir}/applications/pdf-unlocker.desktop
install -Dm644 %{_sourcedir}/pdf-unlocker.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/pdf-unlocker.png

%files
%{_bindir}/pdf-unlocker
%{_datadir}/applications/pdf-unlocker.desktop
%{_datadir}/icons/hicolor/256x256/apps/pdf-unlocker.png
