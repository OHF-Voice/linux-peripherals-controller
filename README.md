# Linux Peripheral Controller

[![CI](https://github.com/OHF-Voice/linux-peripherals-controller/actions/workflows/docker-build-release.yml/badge.svg)](https://github.com/OHF-Voice/linux-peripherals-controller/actions/workflows/docker-build-release.yml) [![GitHub License](https://img.shields.io/github/license/OHF-Voice/linux-peripherals-controller)](https://github.com/OHF-Voice/linux-peripherals-controller/blob/main/LICENSE.md)

One service for the hardware peripherals (LED rings, buttons, HAT boards, USB devices) of [Linux-Voice-Assistant](https://github.com/OHF-Voice/linux-voice-assistant) (LVA).

LPC is its own ESPHome device in Home Assistant: it brings the LEDs, buttons, child lock and sensors of the hardware into Home Assistant. It can also connect to LVA over version 2 of the [peripheral WebSocket API](https://github.com/OHF-Voice/linux-voice-assistant/blob/main/docs/peripheral_api/readme.md), so the LEDs show the state of the assistant and the buttons control it. It runs as a Docker container or as a systemd service and is meant to replace the separate peripheral scripts in the `examples/` folder of LVA.

> [!NOTE]
> LPC is under construction. The drivers and device types below are written from the examples of LVA and the vendor sources, but were not tried on the hardware yet.

![Linux Peripheral Controller](docs/images/banner.svg)

[![A project from the Open Home Foundation](https://www.openhomefoundation.org/badges/ohf-project.png)](https://www.openhomefoundation.org/)

## Supported devices

| Device type | Device |
|-------------|--------|
| `respeaker_2mic_v1` | ReSpeaker 2-Mic Pi HAT v1 (3 LEDs, 1 button) |
| `respeaker_2mic_v2` | ReSpeaker 2-Mic Pi HAT v2.0 (3 LEDs, 1 button) |
| `respeaker_4mic` | ReSpeaker 4-Mic Array HAT (12 LEDs) |
| `respeaker_xvf3000` | ReSpeaker USB Mic Array v2.0 with XMOS XVF3000 (12 LEDs) |
| `jabra_speak_410` | Jabra Speak 410 (4 buttons, fixed LED states) |
| `satellite1` | Satellite1 HAT through the daemon of its SDK (24 LEDs, 3 buttons, temperature, humidity and light sensors) |

Details in [Configuration](docs/configuration.md#device-types).

## Planned peripherals

- ReSpeaker lite (USB)

## Hardware notes

> [!NOTE]
> **ReSpeaker lite:** the LED works without changes. The USR and MUTE buttons only work properly after a small solder bridge on each: the two pads to bridge are right next to each other.

## Installation

See [Installation](docs/install.md): Docker Compose or without Docker as a systemd service.

## Parameter overview

There is an environment variable for each parameter, see [Configuration](docs/configuration.md).

| Parameter | Environment variable | Default | Description |
|-----------|----------------------|---------|-------------|
| `--device-type` | `DEVICE_TYPE` | | Type of the device, required (for example `respeaker_2mic_v1`) |
| `--device-config` | `DEVICE_CONFIG` | | TOML file with the settings of this device |
| `--lva-host` | `LVA_HOST` | `localhost` | Host of the LVA peripheral WebSocket API |
| `--lva-port` | `LVA_PORT` | `6055` | Port of the LVA peripheral WebSocket API |
| `--host` | `HOST` | `0.0.0.0` | Address the ESPHome API for Home Assistant listens on |
| `--port` | `PORT` | `6054` | Port of the ESPHome API for Home Assistant |
| `--name` | `CLIENT_NAME` | `lpc-<MAC>` | Device name in Home Assistant and over mDNS |
| `--mac-address` | `MAC_ADDRESS` | MAC of the default route interface, locally administered bit flipped | MAC address the device is known by in Home Assistant, never the one of LVA |
| `--enable-zeroconf` | `ENABLE_ZEROCONF` | `1` | Announce the ESPHome API over mDNS |
| `--enable-encryption` | `ENABLE_ENCRYPTION=1` | off | Encrypt the ESPHome API with a key |
| `--encryption-key-file` | `ENCRYPTION_KEY_FILE` | `encryption.key` next to the state file | File with the encryption key |
| `--state-file` | `STATE_FILE` | `state.json` (`/data/state.json` in Docker) | Keeps the child lock and the light across restarts |
| `--simulate-hardware` | `SIMULATE_HARDWARE=1` | off | Open no hardware, only log the LEDs |
| `--debug` | `ENABLE_DEBUG=1` | off | Print DEBUG messages to console |

## Development

```sh
./script/setup --dev      # create .venv and install the dev dependencies
./script/lint_black --auto && ./script/lint_isort --auto
./script/lint             # black, isort, flake8, pylint, mypy
./script/tests            # unit tests
```

Pull requests target `main`. See [CONTRIBUTING](.github/CONTRIBUTING.md) and the [AI policy](.github/AI_POLICY.md).

## License

[Apache License 2.0](LICENSE.md)
