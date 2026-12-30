#!/bin/sh
# BloodType installer & upgrader (macOS Apple Silicon; Linux x86_64 when published)
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/TheFreeIntelligenceCompany/bloodtype/main/install.sh | sh
# Upgrade:
#   Re-run the same command anytime to upgrade to the latest release.
# Optional env vars:
#   BLOODTYPE_VERSION     Pin a tag (e.g. v0.1.55); defaults to latest GitHub release.
#   BLOODTYPE_INSTALL_DIR Target bin dir (default: ~/.local/bin).
set -eu

REPO="TheFreeIntelligenceCompany/bloodtype"
INSTALL_DIR="${BLOODTYPE_INSTALL_DIR:-$HOME/.local/bin}"

OS="$(uname -s)"
ARCH="$(uname -m)"

case "$OS" in
  Darwin) OS_KEY="darwin" ;;
  Linux)  OS_KEY="linux" ;;
  *)
    echo "Error: unsupported OS '$OS'. Build from source: https://github.com/$REPO" >&2
    exit 1
    ;;
esac

case "$ARCH" in
  arm64|aarch64) ARCH_KEY="arm64" ;;
  x86_64|amd64)  ARCH_KEY="x86_64" ;;
  *)
    echo "Error: unsupported architecture '$ARCH'. Build from source: https://github.com/$REPO" >&2
    exit 1
    ;;
esac

if [ -n "${BLOODTYPE_VERSION:-}" ]; then
  TAG="$BLOODTYPE_VERSION"
else
  TAG="$(curl -fsSL "https://api.github.com/repos/$REPO/releases/latest" \
    | sed -n 's/.*"tag_name"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)"
  if [ -z "$TAG" ]; then
    echo "Error: could not determine latest BloodType release from GitHub." >&2
    exit 1
  fi
fi

VERSION="${TAG#v}"
ARCHIVE="bloodtype-${VERSION}-${OS_KEY}-${ARCH_KEY}.tar.gz"
BASE_URL="https://github.com/$REPO/releases/download/$TAG"

TMPDIR_WORK="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_WORK"' EXIT

echo "Installing BloodType $TAG ($OS_KEY/$ARCH_KEY)..."
if ! curl -fsSL "$BASE_URL/$ARCHIVE" -o "$TMPDIR_WORK/$ARCHIVE"; then
  echo "Error: prebuilt binary '$ARCHIVE' not found for $TAG ($OS_KEY/$ARCH_KEY)." >&2
  echo "Check https://github.com/$REPO/releases/tag/$TAG or build from source with Blood." >&2
  exit 1
fi

curl -fsSL "$BASE_URL/SHA256SUMS.txt" -o "$TMPDIR_WORK/SHA256SUMS.txt"
EXPECTED="$(awk -v f="$ARCHIVE" '$2 == f { print $1 }' "$TMPDIR_WORK/SHA256SUMS.txt")"
if [ -z "$EXPECTED" ]; then
  echo "Error: checksum for $ARCHIVE missing from SHA256SUMS.txt." >&2
  exit 1
fi

if command -v shasum >/dev/null 2>&1; then
  ACTUAL="$(shasum -a 256 "$TMPDIR_WORK/$ARCHIVE" | awk '{ print $1 }')"
elif command -v sha256sum >/dev/null 2>&1; then
  ACTUAL="$(sha256sum "$TMPDIR_WORK/$ARCHIVE" | awk '{ print $1 }')"
else
  echo "Error: neither shasum nor sha256sum is available to verify download." >&2
  exit 1
fi

if [ "$ACTUAL" != "$EXPECTED" ]; then
  echo "Error: SHA-256 mismatch for $ARCHIVE!" >&2
  echo "  expected: $EXPECTED" >&2
  echo "  actual:   $ACTUAL" >&2
  exit 1
fi

tar -xzf "$TMPDIR_WORK/$ARCHIVE" -C "$TMPDIR_WORK"
mkdir -p "$INSTALL_DIR"
mv -f "$TMPDIR_WORK/bloodtype" "$INSTALL_DIR/bloodtype.tmp.$$"
chmod 755 "$INSTALL_DIR/bloodtype.tmp.$$"
# Keep the installed version when the new one cannot run here (e.g. an older glibc).
if ! INSTALLED_VER="$("$INSTALL_DIR/bloodtype.tmp.$$" --version 2>&1)"; then
  rm -f "$INSTALL_DIR/bloodtype.tmp.$$"
  echo "Error: BloodType $TAG does not run on this system; nothing was changed." >&2
  echo "$INSTALLED_VER" >&2
  [ "$OS_KEY" != linux ] || echo "The Linux build needs glibc 2.38 or newer (Ubuntu 24.04, Debian 13)." >&2
  exit 1
fi
mv -f "$INSTALL_DIR/bloodtype.tmp.$$" "$INSTALL_DIR/bloodtype"

echo "Installed bloodtype $INSTALLED_VER -> $INSTALL_DIR/bloodtype"

case ":${PATH:-}:" in
  *":$INSTALL_DIR:"*) ;;
  *)
    echo ""
    echo "Add $INSTALL_DIR to your PATH:"
    echo "  export PATH=\"$INSTALL_DIR:\$PATH\""
    ;;
esac

echo ""
echo "Next step: run 'bloodtype' and type '/private-setup' (or 'bloodtype timp setup')."
echo "★ Like BloodType? Star the repo: https://github.com/TheFreeIntelligenceCompany/bloodtype"
