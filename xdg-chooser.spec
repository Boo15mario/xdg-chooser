Name:           xdg-chooser
Version:        0.1.1
Release:        2%{?dist}
Summary:        Desktop-agnostic default application chooser (GTK4)

License:        MIT
URL:            https://github.com/Boo15mario/xdg-chooser
Source0:        %{name}-%{version}.tar.gz
# cargo vendor output (crates.io dependency closure). The COPR
# builders have no network access, so the build runs fully offline
# against this vendor tree; see the .cargo config written in %%prep.
Source1:        %{name}-%{version}-vendor.tar.xz

ExclusiveArch:  %{rust_arches}

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  pkg-config
BuildRequires:  pkgconfig(gtk4)

%description
XDG Chooser is a desktop-agnostic GTK4 tool for viewing and
changing the default applications for MIME types and URI schemes
(the defaults recorded in mimeapps.list). It fills a gap in the
Access OS WM edition: the tiling session has no GNOME Settings
panel for default applications, so this chooser provides that
function in a fully keyboard-navigable, screen-reader-friendly
window.

The package installs the xdg-chooser binary and its desktop entry.

This package is built for Access OS, a Fedora Remix. It is not
provided or supported by the Fedora Project.

%prep
%autosetup -n %{name}-%{version}
# Vendored crates for the offline COPR build.
mkdir -p .cargo
tar -xJf %{SOURCE1} -C .cargo --strip-components=1 || tar -xJf %{SOURCE1}
cat > .cargo/config.toml <<'EOF'
[source.crates-io]
replace-with = "vendored-sources"
[source.vendored-sources]
directory = ".cargo/vendor"
EOF

%build
export CARGO_HOME=$PWD/.cargo-home
cargo build --release --locked --offline

%install
install -d %{buildroot}%{_bindir}
install -p -m 0755 target/release/xdg-chooser %{buildroot}%{_bindir}/xdg-chooser
install -d %{buildroot}%{_datadir}/applications
install -p -m 0644 data/xdg-chooser.desktop \
    %{buildroot}%{_datadir}/applications/

%files
%license LICENSE
%doc README.md
%{_bindir}/xdg-chooser
%{_datadir}/applications/xdg-chooser.desktop

%changelog
* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.1-2
- Fix "Set as Default" silently not taking effect (Hermes review
  finding #17): when a desktop-specific user mimeapps.list exists
  it outranks the generic file on load, so saves now go to the
  authoritative user file (the desktop-specific one when present,
  otherwise the generic one). The chooser reloads the effective
  settings after saving and shows save failures in the page
  instead of reporting silent success.

* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.1-1
- Initial package of xdg-chooser 0.1.1 for the Access OS COPR:
  binary and desktop entry. Crates.io dependencies are vendored
  (Source1) because the COPR builders have no network access.
