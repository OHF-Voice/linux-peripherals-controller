### Build stage: install the Python dependencies into a virtual environment
# On linux/arm/v7 the dependencies without wheels are built from source (hidapi needs pkg-config, libusb and libudev, cffi needs libffi, as in LVA).
FROM python:3.15-slim-trixie AS build

ARG TARGETARCH

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install --yes --no-install-recommends build-essential pkg-config libffi-dev libusb-1.0-0-dev libudev-dev && \
    apt-get clean

WORKDIR /app

COPY pyproject.toml setup.cfg README.md ./
COPY linux_peripherals_controller/ ./linux_peripherals_controller/

# Version of the package (see [tool.setuptools_scm] in pyproject.toml). The build context has no .git, so the
# workflows pass the version derived from the Git tags. Without it the package gets the fallback version 0+unknown.
# Only this package takes it (..._FOR_LINUX_PERIPHERALS_CONTROLLER), dependencies built from source keep their own version.
ARG VERSION=""

RUN python -m venv .venv && \
    if [ -n "$VERSION" ]; then export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_LINUX_PERIPHERALS_CONTROLLER="$VERSION"; fi && \
    .venv/bin/pip install --no-cache-dir ".[hardware]" && \
    .venv/bin/pip uninstall --yes pip setuptools wheel && \
    find .venv -name '__pycache__' -prune -exec rm -rf {} +

### Runtime stage
FROM python:3.15-slim-trixie

ENV LANG C.UTF-8
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

LABEL \
    org.opencontainers.image.authors="Open Home Foundation" \
    org.opencontainers.image.description="Peripheral controller for Linux-Voice-Assistant (LED, button and HAT drivers)" \
    org.opencontainers.image.documentation="https://github.com/OHF-Voice/linux-peripherals-controller/blob/main/README.md" \
    org.opencontainers.image.licenses="Apache-2.0" \
    org.opencontainers.image.source="https://github.com/OHF-Voice/linux-peripherals-controller" \
    org.opencontainers.image.title="Linux-Peripherals-Controller" \
    org.opencontainers.image.url="https://github.com/OHF-Voice/linux-peripherals-controller" \
    org.opencontainers.image.vendor="Open Home Foundation"

### Install packages:
# - procps:          For pgrep in healthcheck
# - ca-certificates: For encrypted connections
# - libusb-1.0-0:    For the USB LEDs (pyusb)
# - libudev1:        For HID devices (hidapi)
# - git:             Lets docker-compose.dev.yml derive the package version from the mounted .git of the checkout
RUN apt-get update && \
    apt-get install --yes --no-install-recommends \
    procps \
    ca-certificates \
    libusb-1.0-0 \
    libudev1 \
    git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /usr/share/doc /usr/share/man /usr/share/locale

WORKDIR /app

COPY --from=build /app/.venv ./.venv
COPY pyproject.toml setup.cfg ./
COPY linux_peripherals_controller/ ./linux_peripherals_controller/
COPY docker-entrypoint.sh ./

RUN chmod +x docker-entrypoint.sh

ENTRYPOINT ["./docker-entrypoint.sh"]
