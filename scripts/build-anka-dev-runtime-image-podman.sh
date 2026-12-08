#!/usr/bin/env bash
# Build a minimal Linux x86_64 runtime image for the Anka development shell.
#
# This script does NOT compile Anka. It packages the already-built
# dist/anka-linux-x86_64 together with the userspace source mirror required by
# `anka dev` Phase-10 toolchain commands.
#
# Usage:
#   ./scripts/build-anka-dev-runtime-image-podman.sh
#   ./scripts/build-anka-dev-runtime-image-podman.sh --run
#   ./scripts/build-anka-dev-runtime-image-podman.sh --save
#   ./scripts/build-anka-dev-runtime-image-podman.sh --image localhost/anka-dev-runtime:test
#
# Inputs:
#   dist/anka-linux-x86_64
#   userspace/
#
# Output:
#   Podman image: localhost/anka-dev-runtime:latest (default)
#   Optional archive: dist/anka-dev-runtime-linux-x86_64.tar (--save)
#
# The resulting image contains no Rust compiler, Cargo registry, build target
# tree, or build-essential packages.  Its default command is:
#
#   anka dev --userspace /anka/userspace

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

PLATFORM="linux/amd64"
BASE_IMAGE="${ANKA_DEV_RUNTIME_BASE_IMAGE:-docker.io/library/debian:bookworm-slim}"
IMAGE_NAME="${ANKA_DEV_RUNTIME_IMAGE:-localhost/anka-dev-runtime:latest}"
BINARY="${ANKA_DEV_RUNTIME_BINARY:-$PROJECT_ROOT/dist/anka-linux-x86_64}"
SAVE_ARCHIVE="${ANKA_DEV_RUNTIME_ARCHIVE:-$PROJECT_ROOT/dist/anka-dev-runtime-linux-x86_64.tar}"
DO_RUN=false
DO_SAVE=false

while [ "$#" -gt 0 ]; do
    case "$1" in
        --run)
            DO_RUN=true
            shift
            ;;
        --save)
            DO_SAVE=true
            shift
            ;;
        --image)
            [ "$#" -ge 2 ] || { echo "error: --image requires a value" >&2; exit 2; }
            IMAGE_NAME="$2"
            shift 2
            ;;
        --binary)
            [ "$#" -ge 2 ] || { echo "error: --binary requires a path" >&2; exit 2; }
            BINARY="$2"
            shift 2
            ;;
        --archive)
            [ "$#" -ge 2 ] || { echo "error: --archive requires a path" >&2; exit 2; }
            SAVE_ARCHIVE="$2"
            shift 2
            ;;
        --help|-h)
            cat <<EOF_HELP
Build a minimal Podman image for the Anka development shell.

Usage:
  $0 [options]

Options:
  --run             Launch the resulting image interactively after building.
  --save            Save the image to a docker-archive tar file.
  --image NAME      Image tag.
                    default: localhost/anka-dev-runtime:latest
  --binary PATH     Existing Linux x86_64 Anka binary.
                    default: dist/anka-linux-x86_64
  --archive PATH    Archive path used with --save.
                    default: dist/anka-dev-runtime-linux-x86_64.tar
  --help            Show this help.

Environment:
  ANKA_DEV_RUNTIME_BASE_IMAGE   Base image
                                default: docker.io/library/debian:bookworm-slim
  ANKA_DEV_RUNTIME_IMAGE        Default image tag
  ANKA_DEV_RUNTIME_BINARY       Default input binary
  ANKA_DEV_RUNTIME_ARCHIVE      Default archive path

The image contains only the Anka binary, its dynamic runtime supplied by the
small Debian base image, and the repository's userspace/ tree.  It does not
contain Rust, Cargo, source build outputs, or the Linux build toolchain.
EOF_HELP
            exit 0
            ;;
        *)
            echo "error: unknown option: $1" >&2
            exit 2
            ;;
    esac
done

command -v podman >/dev/null 2>&1 || {
    echo "error: podman was not found on PATH" >&2
    exit 1
}

if [ ! -f "$BINARY" ]; then
    echo "error: Linux Anka binary not found:" >&2
    echo "  $BINARY" >&2
    echo "Build it first with:" >&2
    echo "  ./scripts/build-anka-linux-x86_64-podman.sh" >&2
    exit 1
fi

if [ ! -d "$PROJECT_ROOT/userspace" ]; then
    echo "error: userspace directory not found:" >&2
    echo "  $PROJECT_ROOT/userspace" >&2
    exit 1
fi

mkdir -p "$PROJECT_ROOT/dist"

CONTEXT="$(mktemp -d "${TMPDIR:-/tmp}/anka-dev-runtime.XXXXXX")"
cleanup() {
    rm -rf "$CONTEXT"
}
trap cleanup EXIT

cp "$BINARY" "$CONTEXT/anka"
chmod +x "$CONTEXT/anka"
cp -R "$PROJECT_ROOT/userspace" "$CONTEXT/userspace"

cat > "$CONTEXT/Containerfile" <<EOF_CONTAINER
FROM $BASE_IMAGE

COPY anka /usr/local/bin/anka
COPY userspace /anka/userspace

RUN chmod 0755 /usr/local/bin/anka \
    && mkdir -p /workspace

WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/anka"]
CMD ["dev", "--userspace", "/anka/userspace"]
EOF_CONTAINER

echo "Building minimal Anka development runtime image"
echo "  Project:    $PROJECT_ROOT"
echo "  Platform:   $PLATFORM"
echo "  Base image: $BASE_IMAGE"
echo "  Binary:     $BINARY"
echo "  Image:      $IMAGE_NAME"
echo

podman build \
    --platform "$PLATFORM" \
    --tag "$IMAGE_NAME" \
    --file "$CONTEXT/Containerfile" \
    "$CONTEXT"

echo
echo "Smoke testing packaged runtime..."
podman run --rm --platform "$PLATFORM" "$IMAGE_NAME" --version
podman run --rm --platform "$PLATFORM" "$IMAGE_NAME" dev --help >/dev/null

echo
echo "Image size:"
podman image inspect "$IMAGE_NAME" \
    --format '  {{.Size}} bytes  {{.RepoTags}}'

if [ "$DO_SAVE" = true ]; then
    rm -f "$SAVE_ARCHIVE"
    echo
    echo "Saving runtime image archive:"
    echo "  $SAVE_ARCHIVE"
    podman save --format docker-archive -o "$SAVE_ARCHIVE" "$IMAGE_NAME"
    ls -lh "$SAVE_ARCHIVE"
fi

cat <<EOF_DONE

Minimal Anka development runtime image is ready:
  $IMAGE_NAME

Interactive development shell:
  podman run --rm -it --platform $PLATFORM $IMAGE_NAME

The default command is equivalent to:
  anka dev --userspace /anka/userspace

To retain files produced by 'dump', mount a host directory at /workspace, e.g.:
  mkdir -p dist/anka-dev-work
  podman run --rm -it --platform $PLATFORM \\
    -v "$PROJECT_ROOT/dist/anka-dev-work:/workspace:Z" \\
    $IMAGE_NAME
EOF_DONE

if [ "$DO_RUN" = true ]; then
    mkdir -p "$PROJECT_ROOT/dist/anka-dev-work"
    echo
    echo "Launching Anka development shell..."
    exec podman run --rm -it \
        --platform "$PLATFORM" \
        -v "$PROJECT_ROOT/dist/anka-dev-work:/workspace:Z" \
        "$IMAGE_NAME"
fi
