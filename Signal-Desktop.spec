# mock configuration:
# - Requires network for running npm/electron build

%global debug_package %{nil}
# Build id links are sometimes in conflict with other RPMs.
%define _build_id_links none

# Remove bundled libraries from requirements/provides
%global __requires_exclude ^(libffmpeg\\.so.*|libEGL\\.so.*|libGLESv2\\.so.*|libvk_swiftshader\\.so.*|libvulkan\\.so.*)$
%global __provides_exclude ^(libffmpeg\\.so.*|libEGL\\.so.*|libGLESv2\\.so.*|libvk_swiftshader\\.so.*|libvulkan\\.so.*)$
%global __requires_exclude_from ^%{_libdir}/%{name}/resources/app.asar.unpacked/.*$
%global __provides_exclude_from ^%{_libdir}/%{name}/resources/app.asar.unpacked/.*$

#global beta beta.2

%global desktop_id org.signal.Signal

Name:       Signal-Desktop
Version:    8.39.3
Release:    1%{?dist}
Summary:    Private messaging from your desktop
License:    AGPLv3
URL:        https://signal.org/
BuildArch:  aarch64 x86_64

Source0:    https://github.com/signalapp/%{name}/archive/v%{version}%{?beta:-%{beta}}.tar.gz#/Signal-Desktop-%{version}%{?beta:-%{beta}}.tar.gz
Source1:    %{name}-wrapper
Source2:    %{desktop_id}.desktop
Source3:    %{desktop_id}.metainfo.xml
Patch0:     %{name}-fix-build.patch

BuildRequires:  desktop-file-utils
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  git-lfs
BuildRequires:  libappstream-glib
BuildRequires:  libxcrypt-compat
BuildRequires:  lzo
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(pangocairo)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pulseaudio-libs
BuildRequires:  python3

# Explicitly require nodejs-full-i18n to avoid segfault:
# https://github.com/nodejs/node/issues/51752
%if 0%{?rhel} == 9
BuildRequires:  nodejs-full-i18n
BuildRequires:  npm
%else
BuildRequires:  nodejs24-full-i18n
BuildRequires:  nodejs24-npm
%endif

Requires:   libappindicator-gtk3
Requires:   libnotify

%description
Millions of people use Signal every day for free and instantaneous communication
anywhere in the world. Send and receive high-fidelity messages, participate in
HD voice/video calls, and explore a growing set of new features that help you
stay connected. Signal’s advanced privacy-preserving technology is always
enabled, so you can focus on sharing the moments that matter with the people who
matter to you.

Signal Desktop is an Electron application that links with Signal on Android or
iOS.

%prep
%autosetup -p1 -n %{name}-%{version}%{?beta:-%{beta}}

%build
export PATH=$HOME/.local/bin/:$PATH

%if 0%{?rhel} != 9
# The nodejs24 packages only ship versioned binaries:
mkdir -p ~/.local/bin
ln -sf %{_bindir}/node-24 ~/.local/bin/node
ln -sf %{_bindir}/npm-24 ~/.local/bin/npm
ln -sf %{_bindir}/npx-24 ~/.local/bin/npx
%endif
#export pnpm_config_node_version=$(node -p 'require("./package.json").engines.node')

# npm refuses to run in a directory whose package.json requires pnpm:
pnpm_version=$(node -p 'require("./package.json").devEngines.packageManager.version')
(cd ~ && npm install -g --prefix ~/.local pnpm@${pnpm_version})

pnpm install
pnpm run clean-transpile
cd sticker-creator
pnpm install
pnpm run build
cd ..
pnpm run generate
pnpm run prepare-beta-build
pnpm run build-linux

%install
# Main files
install -dm 755 %{buildroot}%{_libdir}/%{name}
install -dm 755 %{buildroot}%{_bindir}

cp -fr release/linux*unpacked/* %{buildroot}%{_libdir}/%{name}

# Icons
for size in 16 24 32 48 64 128 256 512 1024; do
  install -p -D -m 644 build/icons/png/${size}x${size}.png \
    %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/%{name}.png
done

# Wrapper script
mkdir -p %{buildroot}%{_bindir}
cat %{SOURCE1} | sed -e 's|INSTALL_DIR|%{_libdir}/%{name}|g' \
    > %{buildroot}%{_bindir}/signal-desktop
chmod +x %{buildroot}%{_bindir}/signal-desktop

# Desktop file
install -m 0644 -D -p %{SOURCE2} %{buildroot}%{_datadir}/applications/%{desktop_id}.desktop

# AppData file
install -m 0644 -D -p %{SOURCE3} %{buildroot}%{_metainfodir}/%{desktop_id}.metainfo.xml
sed -i -e '/url type="contribute"/d' %{buildroot}%{_metainfodir}/%{desktop_id}.metainfo.xml

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{desktop_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{desktop_id}.metainfo.xml

%files
%doc LICENSE
%{_bindir}/signal-desktop
%{_datadir}/applications/%{desktop_id}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_metainfodir}/%{desktop_id}.metainfo.xml
%{_libdir}/%{name}

%changelog
* Tue Dec 22 2026 Simone Caronni <negativo17@gmail.com> - 8.39.3-1
- Update to 8.39.3.

* Fri Dec 18 2026 Simone Caronni <negativo17@gmail.com> - 8.39.1-2
- Use the nodejs24 packages everywhere except on EL 9 (module).

* Fri Dec 18 2026 Simone Caronni <negativo17@gmail.com> - 8.39.1-1
- Update to 8.39.1.

* Fri Dec 11 2026 Simone Caronni <negativo17@gmail.com> - 8.38.0-1
- Update to 8.38.0.

* Thu Dec 03 2026 Simone Caronni <negativo17@gmail.com> - 8.37.0-1
- Update to 8.37.0.

* Thu Nov 19 2026 Simone Caronni <negativo17@gmail.com> - 8.36.0-1
- Update to 8.36.0.

* Thu Nov 12 2026 Simone Caronni <negativo17@gmail.com> - 8.35.0-1
- Update to 8.35.0.

* Thu Nov 05 2026 Simone Caronni <negativo17@gmail.com> - 8.34.0-1
- Update to 8.34.0.

* Thu Oct 29 2026 Simone Caronni <negativo17@gmail.com> - 8.33.0-1
- Update to 8.33.0.

* Wed Oct 21 2026 Simone Caronni <negativo17@gmail.com> - 8.32.0-1
- Update to 8.32.0.

* Thu Oct 15 2026 Simone Caronni <negativo17@gmail.com> - 8.31.0-1
- Update to 8.31.0.

* Fri Oct 09 2026 Simone Caronni <negativo17@gmail.com> - 8.30.0-1
- Update to 8.30.0.

* Fri Oct 02 2026 Simone Caronni <negativo17@gmail.com> - 8.29.0-1
- Update to 8.29.0.

* Fri Oct 02 2026 Simone Caronni <negativo17@gmail.com> - 8.28.0-2
- Update AppStream metadata.

* Sun Sep 27 2026 Simone Caronni <negativo17@gmail.com> - 8.28.0-1
- Update to 8.28.0.
- Fix build with npm 11.

* Tue Sep 15 2026 Simone Caronni <negativo17@gmail.com> - 8.27.0-1
- Update to 8.27.0.

* Fri Sep 04 2026 Simone Caronni <negativo17@gmail.com> - 8.26.0-1
- Update to 8.26.0.

* Mon Aug 31 2026 Simone Caronni <negativo17@gmail.com> - 8.25.0-1
- Update to 8.25.0.

* Thu Aug 20 2026 Simone Caronni <negativo17@gmail.com> - 8.24.0-1
- Update to 8.24.0.

* Fri Aug 14 2026 Simone Caronni <negativo17@gmail.com> - 8.23.0-1
- Update to 8.23.0.

* Sat Aug 08 2026 Simone Caronni <negativo17@gmail.com> - 8.22.0-1
- Update to 8.22.0.

* Fri Jul 17 2026 Simone Caronni <negativo17@gmail.com> - 8.19.0-1
- Update to 8.19.0.

* Fri Jul 10 2026 Simone Caronni <negativo17@gmail.com> - 8.18.0-1
- Update to 8.18.0.

* Thu Jul 02 2026 Simone Caronni <negativo17@gmail.com> - 8.17.0-1
- Update to 8.17.0.
- Simplify workaround by using nodejs24-full-i18n to get the full ICU data.

* Fri Jun 19 2026 Simone Caronni <negativo17@gmail.com> - 8.15.0-1
- Update to 8.15.0.

* Wed Jun 17 2026 Simone Caronni <negativo17@gmail.com> - 8.14.0-1
- Update to 8.14.0.

* Wed Jun 10 2026 Simone Caronni <negativo17@gmail.com> - 8.13.0-1
- Update to 8.13.0.

* Sun May 31 2026 Simone Caronni <negativo17@gmail.com> - 8.12.0-1
- Update to 8.12.0.

* Thu May 21 2026 Simone Caronni <negativo17@gmail.com> - 8.11.0-1
- Update to 8.11.0.

* Mon May 18 2026 Simone Caronni <negativo17@gmail.com> - 8.10.0-1
- Update to 8.10.0.

* Sat May 09 2026 Simone Caronni <negativo17@gmail.com> - 8.9.1-1
- Update to 8.9.1.
- Patch rolldown to skip Intl.Segmenter, which crashes V8.

* Mon Apr 27 2026 Simone Caronni <negativo17@gmail.com> - 8.8.0-1
- Update to 8.8.0.

* Sat Apr 18 2026 Simone Caronni <negativo17@gmail.com> - 8.7.0-1
- Update to 8.7.0.

* Tue Apr 14 2026 Simone Caronni <negativo17@gmail.com> - 8.6.1-1
- Update to 8.6.1.
- Trim changelog.

* Thu Apr 09 2026 Simone Caronni <negativo17@gmail.com> - 8.6.0-1
- Update to 8.6.0.

* Thu Apr 02 2026 Simone Caronni <negativo17@gmail.com> - 8.5.0-1
- Update to 8.5.0.

* Fri Mar 27 2026 Simone Caronni <negativo17@gmail.com> - 8.4.1-1
- Update to 8.4.1.

* Thu Mar 26 2026 Simone Caronni <negativo17@gmail.com> - 8.4.0-1
- Update to 8.4.0.

* Thu Mar 19 2026 Simone Caronni <negativo17@gmail.com> - 8.3.0-1
- Update to 8.3.0.

* Mon Mar 16 2026 Simone Caronni <negativo17@gmail.com> - 8.2.1-1
- Update to 8.2.1.

* Thu Mar 12 2026 Simone Caronni <negativo17@gmail.com> - 8.2.0-1
- Update to 8.2.0.

* Sat Mar 07 2026 Simone Caronni <negativo17@gmail.com> - 8.1.0-1
- Update to 8.1.0.

* Sun Mar 01 2026 Simone Caronni <negativo17@gmail.com> - 8.0.0-1
- Update to 8.0.0.
