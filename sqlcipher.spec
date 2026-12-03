%define	major 0
%define libname %mklibname %{name} %{major}
%define develname %mklibname %{name} -d

#define _disable_lto 1

%global optflags %{optflags} --rtlib=compiler-rt

Summary:	An SQLite extension that provides 256 bit AES encryption of database files
Name:		sqlcipher
Version:	4.17.0
Release:	1
License:	BSD-style
Group:		System/Libraries
URL:		https://www.zetetic.net/sqlcipher/
Source0:	https://github.com/sqlcipher/sqlcipher/archive/v%{version}/%{name}-%{version}.tar.gz
# autosetup rejects the configure wrapper's --target on a native build.
# Do not mention the configure macro here: rpm expands it inside comments.
%define noconftarget 1

BuildRequires:	make
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(readline)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	tcl

%description
SQLCipher is an SQLite extension that provides transparent 256-bit AES
encryption of database files. Pages are encrypted before being written to
disk and are decrypted when read back. Due to the small footprint and great
performance it’s ideal for protecting embedded application databases and
is well suited for mobile development.

%package -n	%{libname}
Summary:	An SQLite extension that provides 256 bit AES encryption of database files
Group:		System/Libraries

%description -n	%{libname}
SQLCipher is an SQLite extension that provides transparent 256-bit AES
encryption of database files. Pages are encrypted before being written to
disk and are decrypted when read back. Due to the small footprint and great
performance it’s ideal for protecting embedded application databases and
is well suited for mobile development.

This package contains the shared libraries for %{name}

%package -n	%{develname}
Summary:	Development library and header files for the %{name} library
Group:		Development/C
Requires:	%{libname} = %{version}-%{release}
Provides:	%{name}-devel = %{version}-%{release}

%description -n	%{develname}
SQLCipher is an SQLite extension that provides transparent 256-bit AES
encryption of database files. Pages are encrypted before being written to
disk and are decrypted when read back. Due to the small footprint and great
performance it’s ideal for protecting embedded application databases and
is well suited for mobile development.

This package contains the static %{libname} library and its header
files.

%prep
%autosetup -p1

%build
# 4.17 uses SQLite's autosetup. Codec init, the OpenSSL provider, and a
# libsqlcipher soname are required; the default install names are sqlite3.
export CFLAGS="%{build_cflags} -DSQLITE_HAS_CODEC -DSQLITE_EXTRA_INIT=sqlcipher_extra_init -DSQLITE_EXTRA_SHUTDOWN=sqlcipher_extra_shutdown"
export LDFLAGS="%{build_ldflags} -lcrypto -Wl,-soname,lib%{name}.so.%{major}"
%configure \
	--disable-tcl \
	--with-tempstore=yes \
	--dll-basename=lib%{name}
%make_build

%install
%make_install

rm -f %{buildroot}%{_libdir}/*.la
mv %{buildroot}%{_bindir}/sqlite3 %{buildroot}%{_bindir}/%{name}
mkdir -p %{buildroot}%{_includedir}/%{name}
mv %{buildroot}%{_includedir}/*.h %{buildroot}%{_includedir}/%{name}/
mv %{buildroot}%{_libdir}/pkgconfig/sqlite3.pc %{buildroot}%{_libdir}/pkgconfig/%{name}.pc
sed -i \
	-e 's/^Name: SQLite/Name: SQLCipher/' \
	-e 's/-lsqlite3/-l%{name}/' \
	-e 's|^Cflags: -I\${includedir}|Cflags: -I\${includedir}/%{name}|' \
	-e 's/^Libs.private:.*/& -lcrypto/' \
	%{buildroot}%{_libdir}/pkgconfig/%{name}.pc
mv %{buildroot}%{_mandir}/man1/sqlite3.1 %{buildroot}%{_mandir}/man1/%{name}.1

%files
%{_bindir}/%{name}
%{_mandir}/man1/%{name}.1*

%files -n %{libname}
%{_libdir}/lib%{name}.so.*

%files -n %{develname}
%license LICENSE.md LICENSE.txt
%doc CHANGELOG.md README.md
%{_includedir}/%{name}
%{_libdir}/lib%{name}.so
%{_libdir}/pkgconfig/%{name}.pc

