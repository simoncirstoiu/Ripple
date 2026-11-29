# Ripple architecture

What every file of this repository does, how the pieces talk to each other, and what Ripple writes outside its own folder.\
If you add, move or remove a file, update this document in the same pull request.\
`tests/test_architecture_doc.py` fails when a file of the integration is missing here.

## Concepts

The words used in the panel, the entities and the code.

- **Ripple device**\
  A Zigbee router (mains powered, TLSR8258) running Ripple firmware.\
  It still works as a normal switch: relays, buttons, bindings and OTA as before.

- **Beacon**\
  A short radio frame a Ripple device sends 0..10 times per second (5 by default, `beacon_hz`).\
  It is sent to a foreign PAN (`0x5E55`), so other devices drop it and it is never relayed.\
  Normal Zigbee frames of the sender are used too.

- **Line**\
  One sender heard by one receiver: the radio link between two devices.\
  A person crossing it changes its signal (RSSI) by a few dB.\
  Each device keeps up to 10 lines, its **sources**.\
  A line `a-b` is one physical link, whatever rooms `a` and `b` are in.

- **Detection**\
  Per line, the line turns ON when enough recent frames deviate from the line's recent median, and OFF `off_s` seconds after the last hit.\
  Relay switching is not counted as motion.\
  The **Detection** switch of a device turns its detector on or off (off by default on new devices).

- **Sensitivity `s`**\
  One knob per line, 0..100 (default 50).\
  Higher reacts to smaller and shorter changes, lower needs larger and longer ones.\
  Today a line has one sensitivity, the same in every room it is in (per-room sensitivity: firmware#136, ha-addon#94).

- **Hold (`off_s`)**\
  Device: how long a line stays ON after its last hit (default 30 s).\
  Room: how long the room stays in motion after its last line went off.

- **Calibration**\
  Records the empty room for `cal_s` seconds and sets each line to the most sensitive `s` that never fired during that time, minus a safety margin.\
  Run it with nobody in the room.

- **Self-tuning**\
  Optional, per device, off by default since firmware 5.0.6.\
  Moves `s` by at most one level per day and at most 2 levels up or down from the calibrated value, only in quiet hours.

- **Room**\
  A Home Assistant area (or an extra room made in Ripple) with its devices.\
  Its lines are the lines between its devices.\
  It gets a device "Ripple - <room>" with an Occupancy `binary_sensor` for automations.

- **Trigger**\
  How many of a room's lines must detect before the room turns on: `any` (one), `all`, or `custom` (k lines).

- **Zone**\
  On the device, the set of lines that make one zone state.\
  It is reported as `0xff43` together with the per-line state `0xff46`.\
  Ripple maps rooms to zones.

- **Live**\
  A temporary stream of every frame of the selected lines, for watching and tuning a room.\
  It runs only while the panel asks for it, with a limit so it cannot flood the network.

- **Allow writes**\
  Off by default, so Ripple only reads and your changes wait as **pending** (Repairs shows "changes not sent").\
  When it is on, Ripple sends only what differs from the device.

- **Protected device**\
  A device Ripple must never write to or flash (for example the relay of an alarm).\
  Chosen in the setup and in the options.

- **Resync**\
  Every `resync_minutes` Ripple compares the settings with the devices and resends what is pending or different.

- **Binding**\
  A Zigbee binding: a button of one device controls another device (On/Off) directly, without Home Assistant or the coordinator.\
  The Bindings tab shows and changes them, one at a time.\
  Ripple does not create bindings by itself.

- **Board**\
  A row of the board table (`boards.json`): one commercial device model, with the names it reports, its pins (**config string**: relays, buttons, LEDs), power, neutral, and its stock OTA ids.

- **Stock / flashed**\
  Stock means the device still runs its factory firmware.\
  Flashed means it runs Ripple (or another custom firmware) and may report different names.

- **Flash (Install)**\
  Replaces the device's firmware with Ripple over the normal Zigbee OTA of ZHA or Zigbee2MQTT: one universal binary, wrapped in an OTA image with the ids the device accepts, then the board's config string is written.\
  Flash one device at a time.\
  Do not cut the power during a flash.

- **OTA ids**\
  Manufacturer code and image type in the OTA header.\
  A device accepts only an image with the ids it expects.\
  Ripple asks the device and falls back to the board table.

- **Reinterview**\
  After a flash, ZHA or Zigbee2MQTT reads the device again so it shows the new firmware and endpoints.

- **Quirk / converter**\
  Small adapters that teach ZHA (`ripple_quirks.py`) or Zigbee2MQTT (`ripple.js`) the Ripple cluster `0xfc57` and the boards.\
  Ripple writes them itself.

- **SENSE_API**\
  The version of the sensing interface the firmware reports.\
  Ripple configures firmware 5.0.3 to 5.0.6.\
  Older or newer firmware is shown and left untouched.

## The panel

Ripple in the sidebar has four tabs.

### Rooms

- **Room header**\
  Name, **Occupied** or **Clear**, and **Live** while a Live stream runs.\
  **Calibrate room** calibrates every line of the room.\
  Leave the room empty until it ends.\
  **Hide room** hides a room made from a Home Assistant area (the area is not changed).\
  **Delete room** deletes a room made in Ripple, with its settings.

- **Room settings**\
  **Trigger the room when**: any line, all lines or a custom number of lines (see Trigger).\
  **Turn off after leaving**: the room hold (see Hold).\
  These settings belong to the room only and are not written to the devices.

- **Devices in this room**\
  The room's devices, with a button to remove one from the room and **+ Add device** to add one.

- **Detection lines**\
  One row per line of the room, with these columns:\
  **Line**: receiver and sender.\
  **State**: **Detecting** or **Quiet**.\
  **Live signal vs sensitivity**: a gauge of how far the signal moves now, compared with the line's sensitivity (only during Live).\
  **Sensitivity**: the slider with one step more or less.\
  When you move it during Live, the row says if the line would trigger now with the new value.\
  **Last detection**: when the line was last ON.\
  Per line you can also calibrate only that line (the others keep detecting), start Live of that line only, or remove it.

- **New line**\
  Pick the receiver (the Ripple device that listens) and the sender (any Zigbee device it listens to).\
  Senders are grouped in **Heard by this device** (in its neighbour table) and **Not in its neighbour table**.\
  A device listens to at most 10 senders.

- **Recent detections**\
  The line detections of the last 7 days.\
  The history page filters them by line, by hours of the day and by state: **Detecting and quiet**, **Detecting only** or **Quiet only**.

### Devices

- **Device list**\
  Every device with Ripple firmware: name, model, area, Ripple rooms, the senders it listens to and its firmware.\
  **offline** means the device does not answer.\
  Click a row for its page.

- **Device settings, Essentials**\
  Detection, Self-tuning, Beacons per second, Turn off after leaving (the line hold), Calibration duration, Protected device.\
  Changes are kept until **Save to device**.\
  **Read again** reads the settings from the device.\
  **Writes are off** means Allow writes is off and the change stays pending.

- **Device settings, Advanced (firmware)**\
  The detector constants of the firmware, in five groups.\
  Rarely needed: the defaults suit most rooms.\
  Each value shows when to change it and what raising or lowering it does.\
  See "Advanced settings" below.

- **Lines of this device**\
  Every sender the device listens to, per room, with its state, sensitivity, signal level (dBm), packets per second and evidence.\
  Line states:\
  **calibrated**: the line votes and has a calibration.\
  **usable**: the line votes, not calibrated yet.\
  **no_frames**: firmware 5.0.4+, no frames from the sender yet.\
  **low_rate**: firmware 5.0.4+, the sender is heard too rarely to vote (a device without Ripple firmware sends about one frame every 10 s).\
  **below_level_min**: the signal is weaker than **Weakest signal used**.\
  **blind**: the receiver does not count the line for another reason (on firmware before 5.0.4: too few packets to vote).\
  **unknown**: the line diagnostics were not read yet, for example right after a restart.\
  The panel shows **Not usable** with the reason and the numbers for no_frames, low_rate, below_level_min and blind.\
  **not_sent**: the line is saved in Ripple but not written to the device yet.\
  **missing**: the sender is no longer in Home Assistant.

### Bindings

- **Both ways / Controls / Controlled by**\
  Bindings between this device and another, the devices it controls, and the devices that control it.

- **Add binding**\
  **When you press** a button of this device, **also** switch a relay or output (endpoint) of another device.

- **Remove binding**\
  Removes one binding.\
  When a binding exists in both directions, **Only this direction** removes just one of them.

### Firmware

- **Device list**\
  Every Zigbee router with its stock name, the board found for it and the installed firmware.\
  End devices (battery) are not listed: only routers can run Ripple.

- **Choose the board**\
  Ripple proposes the board that matches the names the device reports.\
  **Change the board** lets you pick another one from the table, matching boards first.

- **Install Ripple firmware**\
  Flashes the device (see Flash).\
  The steps shown are: **Preparing the image**, the OTA transfer, **Waiting for the device to come back**, **Writing the board config**, **Checking the new config**, **Re-reading the device**.\
  Devices waiting for another install show **Waiting for the install before it**.

- **Write the board config**\
  For a device that already runs the universal firmware without a board config (blank): writes only the config string, no flash.

## Advanced settings

The detector constants of a device, in the panel (Advanced) and as disabled number entities.\
They are written to the device together, in one tune record.\
Defaults are in brackets.

**Movement check**\
A line detects only if its signal moved recently, so a slow drift with nobody moving is not a detection.

- **Movement stays valid for** (3 s): how long one movement counts.
- **Forget packets after a gap of** (4 s): after a silence this long, the movement check starts over.

**Empty room** (calibration)

- **Share for the empty-room level** (3 %): a signal level seen in at least this share of the empty-room packets counts as normal.
- **Calibrate: minimum capture rate above sensitivity 49** (1.5 fr/s): a line that stored fewer packets per second during Calibrate stays at 49 at most.\
  Zero turns it off.
- **Averaging block length** (10 s): block used for the average, the packet rate and the movement check.
- **Block change counted as movement** (1 dB): a change of the block average this large counts as movement.
- **Calibration memory** (127): when a level reaches this count, every count is halved.
- **Calibration noise allowance** (48): how much of the line's own noise is ignored.\
  Higher is less sensitive.
- **Calibration margin** (0): Calibrate puts the slider this many levels below the most sensitive safe point.\
  Zero picks it from the calibration length.

**Voting**\
Which lines may vote for presence.

- **Minimum packet rate, sender relay state known** (2 fr/s) and **unknown** (3 fr/s): the fewest packets per second for a line to vote.
- **Weakest signal used** (-90 dBm, -88 dBm on firmware 5.0.3): a weaker line does not vote.
- **A silent line stops voting after** (60 s): also how long a sender's relay state is trusted.

**Relays**\
A relay switching changes the radio signal a little, and this must not look like a person.

- **Ignore packets around a relay switch** (1.5 s): packets around a relay toggle, on this device or on the sender, are dropped.
- **Quiet block** (1 dB): the relay effect is learned only from a block this calm.
- **Largest learned correction** (4 dB): a larger correction is refused as "someone moved".
- **Largest relay effect** (8 dB): the largest relay effect that can be learned.

**Reporting**\
How the presence state reaches Home Assistant.

- **Resends of a change** (2): resends of a presence change that Home Assistant did not confirm.
- **Pause between resends** (5 s): the wait between those resends.
- **Resend the state at least every** (30 min): the heartbeat, sent even without a change.

## Entities

Per Ripple device (they join its existing ZHA or Zigbee2MQTT device):

- **Ripple motion** (`binary_sensor`): motion seen by this device.
- **Motion from <sender>** (`binary_sensor`, firmware 5.0.5 and newer): one per line of this device.
- **Detection**, **Self-tuning (24 h)** (`switch`): see Concepts.
- **Raw signal stream (diagnostics)** (`switch`, disabled): the device sends its raw signal samples to Home Assistant, for debugging only.\
  The device turns it off at every restart.
- **Beacons per second**, **Turn off after leaving**, **Calibration duration** (`number`).
- The advanced settings above (`number`, disabled).
- **Calibration** (`sensor`): Calibrated, Needs calibration, Calibrating, or Refused, someone moved (the capture saw movement and was not kept).
- **Calibration time left** (`sensor`): seconds left of a running calibration.
- **Active links** (`sensor`): how many lines vote now.\
  Its attributes list every line with state, sensitivity, signal, packet rate and evidence.
- **Changes not sent** (`sensor`): pending changes of this device.\
  The attribute lists them.
- **Stack used** (`sensor`): the highest stack use the firmware reports, in bytes, to spot memory trouble.

Per room (device "Ripple - <room>"):

- **Motion** (`binary_sensor`, occupancy): the one to use in automations.
- **Room trigger** (`select`) and **Lines needed to trigger** (`number`): see Trigger.
- **Turn off after leaving** (`number`): the room hold.
- **Calibrate** (`button`): calibrates the whole room.

## Options and Repairs

**Settings, Devices and services, Ripple, Configure**

- **Settings**: Allow writes, Protected devices, **Status poll interval** (60 s, how often Ripple reads calibration and link status.\
  Motion comes as events) and **Resync interval** (60 min, only when writes are allowed).
- **Links of a device**: the senders a device listens to (the same as New line in the panel).
- **Rooms**: add, rename or remove rooms made in Ripple.\
  Areas with Ripple devices are rooms automatically.

**Repairs** (Settings, Repairs)

- **Ripple changes not sent**: writes are off and some devices have pending changes.
- **Restart Home Assistant to load the Ripple quirk**: a new `ripple_quirks.py` was written.
- **Ripple devices loaded without the Ripple quirk**: ZHA loaded Ripple devices without the quirk or with an older one.\
  Restart.
- **Ripple quirk file could not be written**: the error says why.
- **Another quirk file for the Ripple devices**: another quirk claims the same models.\
  Remove it.
- **ZHA has no custom_quirks_path**: add it to `configuration.yaml` (see README).
- **Ripple converter not installed in Zigbee2MQTT**: Zigbee2MQTT refused or did not answer `ripple.js`.

## The big picture

```
Ripple switches (TLSR8258, Ripple firmware)
    |  cluster 0xfc57 (manufacturer 0x1141) + Occupancy 0x0406, endpoint 1
    v
ZHA (zigpy)                     or    Zigbee2MQTT + ripple.js external converter
    |                                     |  MQTT
    v                                     v
hacore.py (HassCore)                  z2mcore.py (Z2MCore)    <- one per config entry, same interface
    |                                     |
    +------------------+------------------+
                       |
                       v
              zigbee.py (Zigbee)    <- the only path that reads/writes devices
                       |
                       v
              engine.py (Engine)    <- devices, rooms, lines, settings, sync, live status
                |              |
      store.py (settings)   history.py (7-day detections)
                |
  runtime.py (RippleRuntime)
      +-- entities (binary_sensor, switch, number, select, sensor, button)
      +-- websocket.py + panelpush.py + frontend/ripple-panel.js (sidebar panel)
      +-- flasher.py + boards.py + firmware/ (firmware install)
```

`__init__.py` creates one `RippleRuntime` per config entry.\
The runtime picks the transport from the entry (`stack` is `zha` or `z2m`) and builds everything else on top of it.\
Nothing above `zigbee.py` knows which stack is used.

## Integration files (`custom_components/ripple_presence/`)

### Entry and wiring

- `__init__.py`\
  Integration setup: registers the static path and the sidebar panel, installs the ZHA quirk, creates the `RippleRuntime`, handles unload and device removal from the UI.

- `runtime.py`\
  `RippleRuntime`, one per config entry.\
  It chooses `HassCore` or `Z2MCore` and builds `Zigbee`, `Engine`, `HaStore`, `Bindings`, `Boards`, the flasher and the panel push.\
  It adds and removes entities as devices and rooms appear, removes stale Ripple devices and entities, keeps the Zigbee2MQTT converter saved, and raises the Repairs issues.

- `config_flow.py`\
  Config flow (stack choice, Z2M base topic, protected devices, writes off by default) and options flow (settings, links of a device, extra rooms).

- `const.py`\
  Domain, version, option keys and defaults, number limits, room trigger modes, and the `idents()` helper for device identifiers.

- `manifest.json`\
  Home Assistant manifest: domain, version and dependencies (`http`, `frontend`, `panel_custom`, `websocket_api`, with `zha` and `mqtt` only as after-dependencies).\
  The version must match `const.py` and the release tag.

- `strings.json`, `translations/en.json`\
  UI texts of the config flow, options flow, entities and Repairs issues.

- `icons.json`\
  Entity icons.

- `diagnostics.py`\
  Settings > Devices & services > Ripple > Download diagnostics: engine state, devices, stack status (including whether `ripple.js` is saved in Z2M).

- `brand/`\
  Icon and logo shown by Home Assistant and the Marketplace.

### Talking to devices

- `hacore.py`\
  `HassCore` answers Ripple's requests from inside Home Assistant through ZHA (device and entity registries, zigpy objects, events).\
  Only the `zcl_*` calls send radio traffic.

- `z2mcore.py`\
  `Z2MCore` is the same interface over Zigbee2MQTT, through Home Assistant's MQTT integration.\
  It reads `bridge/devices`, sends requests as `{"ripple": {...}}` to `<base>/<device>/set`, waits for the `ripple_reply`, and saves the external converter with `bridge/request/converter/save`.

- `zigbee.py`\
  `Zigbee` is the attribute transport for cluster 0xfc57 and Occupancy 0x0406, and the single guarded write path.\
  Every write goes through here.\
  It refuses writes when "Allow writes" is off, on protected devices and on devices without Ripple firmware.\
  It defines the error types (`WritesDisabled`, `Protected`, `NotRipple` and others).

- `v5.py`\
  The v5 firmware interface: encodes and decodes sources (lines), tune values, live records, node and link diagnostics, sensitivity scales and API levels (`SENSE_API`).\
  Pure functions, no I/O.

- `attrmap.py`\
  The attribute table of the firmware (id, type, key, access) and helpers to turn device attributes into settings and back.\
  It also tells Ripple firmware apart from other firmware (`firmware_name`).

- `bindings.py`\
  Zigbee bindings of a device, read with ZDO `Mgmt_Bind_req`.\
  Changes go only through the guarded write path.

- `zha_quirk.py`\
  The ZHA quirk source for the Ripple boards (relays, buttons, indicator, covers, sensing cluster).\
  The integration does not import it, `quirk.py` copies it into ZHA's quirk folder.

- `quirk.py`\
  Writes `zha_quirk.py` as `ripple_quirks.py` into ZHA's `custom_quirks_path` (read from `configuration.yaml`) when the content changed.\
  It also detects other quirk files for the same models.

- `z2m/converter.js.jinja`\
  Template of the Zigbee2MQTT external converter: device definitions for the boards plus the `ripple` request channel (read, write, command, bind, OTA).

- `z2m/converter.py`\
  Renders `converter.js.jinja` for the router boards of the board table into `ripple.js`.

### Logic and state

- `engine.py`\
  `Engine` is the core.\
  It discovers devices, keeps rooms and their lines, per-device and per-room settings, pending writes, sync to devices (resync every `resync_minutes`), polling (`poll_interval_s`), calibration, live status and the room motion decision (trigger any, all or custom).

- `store.py`\
  Ripple's own settings (switches, rooms, room meta, bindings) with format migration.\
  `HaStore` keeps them in `.storage/ripple_presence`.

- `history.py`\
  Detections of every line (on / off) for the last 7 days.\
  `HaHistory` keeps them in `.storage/ripple_presence.history`.

- `live.py`\
  Live view: per-room sessions, command 0x02 per receiver, records from the 0xff4e reports, with a budget so Live cannot flood the network.

- `boards.py`\
  Board table: the bundled `boards.json` plus the user's `/config/ripple/boards.json` (re-read when it changes).\
  It matches a device to its board from the names ZHA or Z2M report and validates config strings.

- `boards.json`\
  **Generated** by `dev/make_boards.py` from the firmware's `device_db.yaml`.\
  Do not edit it by hand, put local changes in `/config/ripple/boards.json`.\
  Per board it has names, config string, device type, power, neutral, status, tested, stock OTA ids and `firmware_image_type`.

- `flasher.py`\
  Firmware install.\
  `FirmwareFiles` lists the bundled and the user's binaries and builds OTA images (cached).\
  `Flasher` (ZHA) and `Z2MFlasher` (Zigbee2MQTT) find the OTA ids the device accepts (asked from the device first, the board table as fallback), send the image, wait for the device to come back, write the board config and reinterview it.

- `firmware/Ripple-vX.Y.Z.bin`\
  The universal Ripple firmware shipped with this release.\
  One binary serves all TLSR8258 boards.\
  The board config is written after the flash.

### Home Assistant entities and UI

- `entity.py`\
  Base classes: switch entities join the existing ZHA or Z2M device, room entities get a "Ripple - <room>" service device.

- `binary_sensor.py`\
  Motion per room (the occupancy you use in automations), per device and, on firmware 5.0.5 and newer, per line.

- `switch.py`\
  Detection on/off per device and per room, self-tuning, raw signal stream, boolean detector constants (disabled by default).

- `number.py`\
  Device and room settings (hold time, beacon rate, calibration time, trigger k) and the detector constants (disabled by default).

- `select.py`\
  Room trigger mode: any, all or a custom number of lines.

- `sensor.py`\
  Diagnostic sensors of each Ripple device (calibration, links, pending writes, counters).

- `button.py`\
  Calibrate a whole room.

- `websocket.py`\
  Websocket commands of the panel: state, rooms, candidates, settings, sources, calibrate, live stream, firmware, bindings.

- `panelpush.py`\
  Pushes the panel state over the websocket: a snapshot on subscribe, then only the changes, merged inside a short window.

- `frontend/ripple-panel.js`\
  The sidebar panel (Rooms, Devices, Bindings, Firmware tabs).\
  Plain JavaScript web component, no build step.

## What Ripple writes outside its folder

Removing the integration does not delete these files.\
Delete them by hand if you want a clean removal, with Home Assistant stopped for the `.storage` files.

- `<custom_quirks_path>/ripple_quirks.py` (ZHA only)\
  Written by `quirk.py`, at every Home Assistant start when the content changed.\
  ZHA needs the quirk to expose the Ripple cluster and the board's relays and buttons.\
  If you delete it, it is rewritten at the next start.\
  ZHA loads it at the start after that, and Repairs tells you to restart.

- `external_converters/ripple.js` in the Zigbee2MQTT data folder (Z2M only)\
  Written by `runtime.py` through `bridge/request/converter/save`, after start and on every Z2M reconnect, when the code changed.\
  Zigbee2MQTT needs it to talk to Ripple devices and to carry Ripple's requests.\
  If you delete it, it is saved again at the next Home Assistant start or Z2M reconnect.\
  Until then Ripple cannot reach the devices.

- `/config/ripple/boards.json`\
  Written by you, optional.\
  It holds your own boards or overrides on top of the bundled table.\
  If you delete it, only the bundled table is used.

- `/config/ripple/firmware/`\
  Written by you (extra binaries) and by `flasher.py` (`cache/`).\
  It holds binaries other than the bundled one and the OTA images built per device type.\
  Deleting it is safe.\
  The cache is rebuilt on the next flash.

- `.storage/ripple_presence`\
  Written by `store.py`.\
  It holds rooms, switch and room settings, and bindings.\
  If you delete it, the rooms and settings in Ripple are lost (devices keep what was written to them).\
  Delete it only with Home Assistant stopped.

- `.storage/ripple_presence.history`\
  Written by `history.py`.\
  It holds the last 7 days of line detections.\
  If you delete it, the history starts empty.

## Main flows

**Start**\
`__init__.py` installs the quirk (ZHA) and creates the runtime.\
The runtime loads the store, waits `poll_interval_s` before the first device reads and saves the Z2M converter (Z2M).\
Then `Engine.refresh()` discovers the devices and the entities are added.

**From a report to motion**\
The switch sends the zone state (0xff43) and the per-line state (0xff46) in one report, plus Occupancy.\
`HassCore` (ZHA events) or `Z2MCore` (MQTT `ripple` payload) passes it to the engine and `v5.py` decodes it.\
The engine updates lines and rooms and decides the room motion from its trigger, and `binary_sensor.py` publishes it.\
`history.py` records the line change.\
`panelpush.py` sends it to open panels.

**A setting change**\
Panel or entity > `websocket.py` or entity > `Engine` > `store.py` (saved) > `Zigbee` write.\
The write is sent only if writes are allowed and the device is not protected.\
If the device is unreachable the write stays pending and the resync retries it.

**A flash**\
Panel > `websocket.py` > `Flasher` or `Z2MFlasher`.\
Ripple picks the board (`boards.py`) and asks the device for its OTA ids, falling back to the board table.\
It builds the image (`FirmwareFiles`) and sends it over OTA through ZHA or Z2M.\
It waits for the device, writes the config string and reinterviews it.

## Outside the integration

- `dev/make_boards.py`\
  Regenerates `boards.json` from the firmware's `device_db.yaml` with `python3 dev/make_boards.py <device_db.yaml>`.\
  It keeps only TLSR8258 boards.

- `tests/`\
  Unit and integration tests (`pytest`, run in Docker, see CONTRIBUTING).\
  `fake_core.py` is a fake transport.\
  `fixtures/` are recorded device sets.\
  The `*.mjs` files test the panel and the Z2M converter with Node.

- `.github/workflows/release-zip.yml`\
  On a published GitHub release, it builds `ripple_presence.zip` and attaches it (the Marketplace installs from it and counts downloads).\
  It runs only on GitHub.

- `.github/FUNDING.yml`\
  Sponsor button of the GitHub repository.

- `hacs.json`\
  Marketplace metadata: name, minimum Home Assistant version, release zip name.

- `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, `LICENSE`, `licenses/`, `THIRD_PARTY_NOTICES.md`\
  Documentation, changes per version, contribution rules and CLA, PolyForm Noncommercial license, licenses of bundled third-party code.
