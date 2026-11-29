# Changelog

All notable changes to Ripple for Home Assistant.

Issue numbers refer to the GitHub repository.

## 1.0.44 (2026-11-29)

### Fixed

- The panel shows why a line is not usable on firmware 5.0.4 or newer: no frames from the sender, too few frames per second, or a signal weaker than **Weakest signal used** (#10).
- A sender without Ripple firmware is heard about once every 10 s, so its lines stay not usable, and the panel now says so.
- On firmware 5.0.4 or newer, the rooms list shows a room as Occupied only from lines that vote.
- Live still shows the raw signal of every line, for debugging.

### Changed

- New line states `no_frames`, `low_rate` and `unknown` in the `links` attribute of the line sensor, see `docs/ARCHITECTURE.md`.

## 1.0.43 (2026-11-29)

### Fixed

- Zigbee2MQTT: Ripple switches are recognised again after a restart, when their firmware version arrives after the device list.

## 1.0.42 (2026-11-29)

### Added

- Install downloads are counted in the Home Assistant Marketplace: every release ships `ripple_presence.zip`, and the Marketplace installs from it.
- `docs/ARCHITECTURE.md` explains the concepts, the panel, the advanced settings, the entities and every file.

### Fixed

- Zigbee2MQTT: flashing works on devices that already run tuya-zigbee-switch firmware (#9).

## 1.0.41 (2026-11-26)

### Fixed

- Zigbee2MQTT: flashing works on devices whose stock firmware reports the OTA image type 0xFFFF (#5).

## 1.0.40 (2026-11-26)

### Fixed

- Zigbee2MQTT: Ripple found no devices when another integration used device identifiers with more than two parts (#4).

## 1.0.39 (2026-11-24)

### Changed

- Ships Ripple firmware 5.0.6, where self-tuning is off by default.
- New devices start with detection and self-tuning off.
- Devices already set up keep their settings.

## Before 1.0.39 (2026-10-31 to 2026-11-10)

Versions 1.0.0 to 1.0.38 built the integration as it is today:

- Room presence from the radio links between Ripple devices, with one motion sensor per room.
- Rooms from Home Assistant areas, plus rooms made in Ripple.
- Lines with one sensitivity each, calibration of a line or a whole room, and optional self-tuning.
- Room trigger on any, all or a custom number of lines.
- Live view of the signal, and a 7-day history of detections.
- Ripple panel in the sidebar with Rooms, Devices, Bindings and Firmware tabs.
- Firmware install from the panel, with a board table of TLSR8258 boards.
- Zigbee2MQTT support next to ZHA.
- Read-only by default, protected devices, and one guarded write path.
