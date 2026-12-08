# Linux Peripheral Controller - Installation

LPC is its own ESPHome device in Home Assistant: it brings the LEDs, buttons, child lock and sensors of the hardware into Home Assistant (port `6054`). It can also connect to [Linux-Voice-Assistant](https://github.com/OHF-Voice/linux-voice-assistant) (LVA) over version 2 of its peripheral WebSocket API (port `6055`), so the LEDs show the state of the assistant and the buttons control it. LPC runs as a Docker container (recommended) or directly on the system as a systemd service.

## Prerequisites

- Docker and Docker Compose, or Python 3.13 for the installation without Docker
- For the connection to LVA: a running LVA with the peripheral API enabled (it is on by default). Without LVA, LPC still runs and reports its hardware to Home Assistant.

## A) Docker Compose (recommended)

```sh
git clone https://github.com/OHF-Voice/linux-peripherals-controller.git
cd linux-peripherals-controller
cp .env.example .env
docker compose up -d
docker compose logs -f
```

The container uses `network_mode: host`, so `localhost` reaches LVA when both run on the same machine. If LVA runs on another machine, set `LVA_HOST` in `.env`.

The container runs `privileged`, so it reaches the hardware of every device type: GPIO (`/dev/gpiochip*`), SPI (`/dev/spidev*`), USB (`/dev/bus/usb`) and HID (`/dev/hidraw*`). The child lock, the light and the encryption key are kept in the volume `data` (`/data` in the container).

The device configuration is read from the volume `config` (`/config` in the container). Docker stores it on the host, for example in `/var/lib/docker/volumes/linux-peripherals-controller_config/_data` (`linux-peripherals-controller` is the name of the compose project, taken from the folder, check it with `docker volume ls`). Create the volume with `docker compose up -d`, copy your `device.toml` there, set `DEVICE_CONFIG="/config/device.toml"` in `.env` and restart:

```sh
sudo cp device.toml /var/lib/docker/volumes/linux-peripherals-controller_config/_data/
docker compose up -d --force-recreate
```

Show the encryption key with `docker compose exec linux-peripherals-controller cat /data/encryption.key`.

For the Satellite1 HAT, install the [Satellite1-RPi-SDK](https://github.com/FutureProofHomes/Satellite1-RPi-SDK) first and uncomment the `/run/satellite1` volume in `docker-compose.yml`, see [Satellite1 HAT](configuration.md#satellite1-hat).

For the ReSpeaker HATs, SPI has to be enabled on the Raspberry Pi: add `dtparam=spi=on` to `/boot/firmware/config.txt` and reboot (the Seeed driver installer does this).

## B) Without Docker (systemd)

LPC runs from a checkout of the repository in its own virtual environment and is started by systemd with the same `docker-entrypoint.sh` as the container: no Docker is used, only the start script. The settings are the environment variables of the [Parameter overview](configuration.md), set with `Environment=` lines in the service.

LPC needs Python 3.13. Debian 13 (Trixie) and Raspberry Pi OS based on it ship it, older releases such as Debian 12 (Bookworm) do not.

Install the packages to build the hardware drivers:

```sh
sudo apt-get update
sudo apt-get install -y git python3.13 python3.13-venv python3.13-dev build-essential pkg-config libffi-dev libusb-1.0-0-dev libudev-dev
```

Clone the repository and install LPC with its hardware drivers:

```sh
git clone https://github.com/OHF-Voice/linux-peripherals-controller.git
cd linux-peripherals-controller
script/setup
.venv/bin/pip install -e ".[hardware]"
```

`script/setup` installs LPC without the hardware drivers (`gpiod`, `hidapi`, `pyusb`, `spidev`), the second command adds them. Without them only `SIMULATE_HARDWARE="1"` works.

Copy your `device.toml` (see [Device configuration](configuration.md#device-configuration)) into the folder, for example `/home/pi/linux-peripherals-controller/device.toml`.

Create the service:

```sh
sudo systemctl edit --force --full linux-peripherals-controller.service
```

Paste the following content into the file:

```ini
[Unit]
Description=Linux-Peripherals-Controller
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/linux-peripherals-controller
Environment=DEVICE_TYPE="respeaker_2mic_v1"
Environment=STATE_FILE="/home/pi/linux-peripherals-controller/state.json"
# Environment=DEVICE_CONFIG="/home/pi/linux-peripherals-controller/device.toml"
# Environment=ENABLE_DEBUG="1"
# Environment=LVA_HOST="localhost"
# Environment=LVA_PORT="6055"
# Environment=CLIENT_NAME="lpc-kitchen"
# Environment=MAC_ADDRESS="02:00:00:00:00:01"
# Environment=HOST="0.0.0.0"
# Environment=PORT="6054"
# Environment=ENABLE_ZEROCONF="1"
# Environment=ENABLE_ENCRYPTION="1"
# Environment=ENCRYPTION_KEY_FILE="/home/pi/linux-peripherals-controller/encryption.key"
# Environment=SIMULATE_HARDWARE="1"
ExecStart=/home/pi/linux-peripherals-controller/docker-entrypoint.sh
# ExecStart=/home/pi/linux-peripherals-controller/docker-entrypoint.sh --additional-parameter-if-you-want
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

💡 **Note:** Replace `pi` with the user that runs LPC and set `DEVICE_TYPE` to your device. `STATE_FILE` has to be set: without it the start script uses `/data/state.json`, the path in the container. The encryption key is created next to the state file unless `ENCRYPTION_KEY_FILE` is set.

The container gets all hardware through `privileged`, a service only what its user may open:

- GPIO (`/dev/gpiochip*`) and SPI (`/dev/spidev*`) of the ReSpeaker HATs: add the user to the groups `gpio` and `spi` (both exist on Raspberry Pi OS): `sudo usermod -a -G gpio,spi pi`, then log in again or reboot. SPI has to be enabled: add `dtparam=spi=on` to `/boot/firmware/config.txt` and reboot.
- USB and HID devices (ReSpeaker USB Mic Array, Jabra Speak 410) belong to root by default. A udev rule gives the user access, for example in `/etc/udev/rules.d/99-linux-peripherals-controller.rules`, followed by `sudo udevadm control --reload-rules && sudo udevadm trigger` and replugging the device:

  ```
  # ReSpeaker USB Mic Array v2.0 (XMOS XVF3000)
  SUBSYSTEM=="usb", ATTR{idVendor}=="2886", ATTR{idProduct}=="0018", MODE="0660", GROUP="plugdev"
  # Jabra Speak 410 (HID)
  KERNEL=="hidraw*", ATTRS{idVendor}=="0b0e", MODE="0660", GROUP="plugdev"
  ```

  The user has to be in the group `plugdev` (`sudo usermod -a -G plugdev pi`).
- Satellite1 HAT: install the [Satellite1-RPi-SDK](https://github.com/FutureProofHomes/Satellite1-RPi-SDK) first. The user needs access to the socket `/run/satellite1/satellite1d.sock` of the SDK daemon.

The groups and the udev rule were not tried on the hardware yet. If a device cannot be opened, LPC logs the error and exits, see the log below.

Reload systemd and start the service:

```sh
sudo systemctl daemon-reload
sudo systemctl enable linux-peripherals-controller
sudo systemctl start linux-peripherals-controller
```

💡 **Note:** To change a setting, edit the `Environment=` lines with `sudo systemctl edit --full linux-peripherals-controller.service` and restart the service.

Check the service and its log:

```sh
sudo systemctl status linux-peripherals-controller
journalctl -u linux-peripherals-controller -f
```

The encryption key is in the key file, by default `encryption.key` next to the state file.

To update, pull the repository and restart the service:

```sh
git pull
.venv/bin/pip install -e ".[hardware]"
sudo systemctl restart linux-peripherals-controller
```

## C) Connecting to Home Assistant

Home Assistant discovers LPC over mDNS as an ESPHome device (port `6054`). Add it in the ESPHome integration. With `ENABLE_ZEROCONF="0"` add it by hand with the IP address of the machine and port `6054`.

## Development image

`docker-compose.dev.yml` uses the `nightly` image of the PR registry and mounts the source code into the container. Its `venv` service installs the package of your checkout and the dependencies of the local `pyproject.toml` into the volume `venv` at every start; the version LPC reports is read from the `.git` of your checkout (mounted read-only) and marked with `development`, see [Version](behavior.md#version). After a new image remove the volume (`docker volume rm <project>_venv`), so that the environment is taken from the image again.

```sh
docker compose -f docker-compose.dev.yml up
```
