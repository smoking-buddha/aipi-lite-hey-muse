# AIPI Lite "Hey Muse" hands-free firmware: wake word and live voice calls with Meta Muse

An unofficial firmware build that turns an **AIPI Lite** (ESP32-S3 AI voice gadget) into a
hands-free **Meta Muse** device: say **"Hey Muse"** or tap the button to start a live voice
call, instead of holding the button for every message.

It is Meta's open-source [Muse Gadget SDK](https://github.com/facebookincubator/muse-gadget-sdk)
firmware, compiled for the AIPI Lite with live calls and the wake word switched on,
plus one small patch so the wake word starts a call. This page is a full step-by-step guide:
installing Muse on AIPI Lite, installing Python and esptool, backing up, flashing, turning on
the wake word, adding a phone hotspot, and going back to the stock AIPI (XDC) firmware.

**Looking for AIPI Lite EVO?** This build is for the AIPI Lite only. See the [FAQ](#faq).

> **Read this first**
>
> - **Unofficial.** Not made, supported or endorsed by Meta or AIPI. No warranty of any kind.
> - **You can brick or wipe your device.** Flashing is at your own risk. Take the backup in Step 5 before anything else.
> - **Warranty.** AIPI's warranty statement covers Muse installed from AIPI's own site. Assume it does not cover this build.
> - **AIPI Lite only.** Not built or tested for AIPI Lite EVO or any other device.
> - **No over-the-air updates.** This build stays as it is until you flash something else.
> - **Battery.** Wake-word listening keeps the microphone on and drains the battery much faster.
> - **Muse account required.** Muse is for people 18+ in the United States and Canada. The Muse Gadget SDK Terms apply to you.
> - **Never share your SDK token.** Not in a screenshot, a forum post or a chat. There is no token inside these files.

## What has actually been tested

Tested on **one** AIPI Lite that was already running AIPI's official Muse build.

| Item | Status |
| --- | --- |
| Flashes and verifies cleanly | Confirmed |
| Boots and stays up | Confirmed |
| Pairing, Wi-Fi and token survive the upgrade | Confirmed |
| Adding a second Wi-Fi network (phone hotspot) | Confirmed |
| Tap the button to start a live call | Confirmed |
| "Hey Muse" starts a live call | Confirmed |
| Hold the button for a voice note | **Not yet confirmed** |

One device is a small sample. Treat this build as experimental. Reports are welcome in Issues.

## What it is meant to do

| Action | Result |
| --- | --- |
| Say "Hey Muse" | Starts a live call (after you turn Wake word on) |
| Tap the right button | Starts a live call |
| Press the right button again | Hangs up |
| Hold the right button | Sends a voice note |

- A silent call hangs up after 5 minutes. A call can run 2 hours at most. Muse's servers may end it sooner.
- Calls are turn-taking: the microphone is off while Muse is speaking.
- Saying "goodbye" may not hang up. Use the button.
- The wake phrase is fixed. See [Can I change the wake word?](#can-i-change-the-wake-word)

## What you need

- An AIPI Lite and a USB-C **data** cable (charge-only cables will not work)
- A Windows PC (Mac and Linux work too, with a different port name)
- A Muse account and the Muse app on your phone
- 2.4 GHz Wi-Fi with a password
- Chrome or Edge for Step 1

## Step 1: Install AIPI's official Muse build

Do this first. It sets up pairing, Wi-Fi and your token, which this build then keeps.

1. Go to <https://muse.aipi.com/> in Chrome or Edge and follow AIPI's installer.
2. It asks for a Muse SDK token, which you create at <https://gadgets.muse.ai/settings/sdk-tokens>.
3. Pair the device in the Muse app and join your Wi-Fi, as AIPI's page describes.
4. Check that it works: hold the right button, talk, release.
5. **Close the installer browser tab.** It holds the USB port and causes "Access is denied" later.

## Step 2: Install Python

1. Download Python from <https://www.python.org/downloads/> and run the installer.
2. On the first screen, tick **Add python.exe to PATH**, then click Install Now.
3. Open **PowerShell** (Start menu, type PowerShell) and check it:

   ```
   python --version
   ```

   You should see `Python 3.` followed by more numbers. If you see an error, restart the PC and try again.

## Step 3: Install the flashing tools

In PowerShell:

```
python -m pip install --upgrade esptool pyserial
```

## Step 4: Download the files and find your port

1. On this page click **Code > Download ZIP**, then unzip it.
2. In PowerShell, move into the unzipped folder. For example:

   ```
   cd C:\aipi
   ```

3. Plug in the AIPI Lite and list the ports:

   ```
   python -m serial.tools.list_ports -v
   ```

   Look for the entry with `VID:PID=303A:1001`. Its name, such as `COM5`, is your port.
   Use it wherever these steps say `COMx`. Ignore Bluetooth entries.

## Step 5: Back up the whole device

This is your way back. Do not skip it. It takes about two minutes.

```
python -m esptool --chip esp32s3 -p COMx read-flash 0 0x1000000 aipi-backup.bin
```

Keep `aipi-backup.bin` somewhere safe. It contains your pairing and Wi-Fi details, so **never share it**.

## Step 6: Clear three unused storage areas

These areas can hold leftovers from AIPI's earlier system. Run each line and wait for it to finish:

```
python -m esptool --chip esp32s3 -p COMx erase-region 0x830000 0x200000
```
```
python -m esptool --chip esp32s3 -p COMx erase-region 0xa30000 0x400000
```
```
python -m esptool --chip esp32s3 -p COMx erase-region 0xe30000 0x1d0000
```

Do **not** use `erase-flash`. That wipes your pairing, Wi-Fi and token.

## Step 7: Flash the firmware

Copy this as **one single line**:

```
python -m esptool --chip esp32s3 -p COMx -b 460800 write-flash --flash-mode dio --flash-freq 80m --flash-size keep 0x0 bootloader.bin 0x10000 partition-table.bin 0x1d000 ota_data_initial.bin 0x20000 muse-gadget.bin
```

Each of the four files should end with **Hash of data verified**. The device then restarts.

## Step 8: Turn on the wake word and test

1. Wait for the face to appear. It should rejoin Wi-Fi by itself.
2. Press the **left** button to open the quick menu, go to **Wake word** and switch it On.
3. In the same menu, **Live call > Start** is the surest way to test a call.
4. Then try a quick tap of the right button, and saying "Hey Muse".

Keep it on USB power while testing.

## Adding another Wi-Fi network (phone hotspot)

The device remembers up to 8 networks and joins the strongest one in range, so you only add a network once.

1. Turn on the hotspot and keep the phone nearby. On an iPhone, switch on **Maximize Compatibility**, because the device only sees 2.4 GHz.
2. Close any other program using the port.
3. In PowerShell, from the same folder:

   ```
   python add-wifi.py COMx
   ```

4. Type the network name, press Enter. Type the password, press Enter.
5. After about 30 seconds it prints `RESULT: Wi-Fi is UP` or not.

The password is sent only to your device over the USB cable. Your typing is visible on screen, so mind who is looking.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Access is denied` or `PermissionError` | Another program holds the port. Close the AIPI installer tab and any serial window, unplug and replug. |
| Port not found | Run the list-ports command again. Try another cable; many are charge-only. |
| `python` is not recognized | Reinstall Python with **Add python.exe to PATH** ticked, then reopen PowerShell. |
| Screen says an SDK token is needed | See below. |
| Device asks to pair again | Hold the right button 5 seconds, then in the Muse app: Settings > Devices > Developer mode on > Add Device. |
| It will not connect on hotspot | Check Maximize Compatibility, and that name and password match exactly, capitals included. |
| "Hey Muse" does nothing | Check Wake word is On in the left-button menu. Speak close to the device. |

**Entering an SDK token.** Create one at <https://gadgets.muse.ai/settings/sdk-tokens>, then:

```
python -m serial.tools.miniterm COMx 115200 -e
```

Type `>sdk_token` then an equals sign, then your token, with no spaces, and press Enter. Wait for `@sdk_token ok`, then press Ctrl+] to quit.
Every command must start with `>`. Without it, each letter you type acts as a button press on the device.

## Going back

- **To the official Muse build you had:** write your backup back.

  ```
  python -m esptool --chip esp32s3 -p COMx -b 460800 write-flash 0 aipi-backup.bin
  ```

- **To AIPI's original system:** use the switch-back option on <https://muse.aipi.com/>.

## Can I change the wake word?

Not with a setting. The wake word is a trained listening model built into the firmware, and this build
only contains "Hey Muse". Another phrase means training a new model and rebuilding the firmware.

## FAQ

**Does the AIPI Lite have a wake word?**
On AIPI's own XDC system the wake word is "computer". AIPI's official Muse build has no wake word; you hold the button to talk. This build adds "Hey Muse".

**Can I talk to Muse on an AIPI Lite without holding the button?**
Yes, that is what this build is for. "Hey Muse" or one tap starts a live voice call.

**Does this work on the AIPI Lite EVO?**
Not tested and not supported. The firmware was compiled for the AIPI Lite board only. AIPI's official installer at muse.aipi.com supports both models, so EVO owners can use that. Please do not flash these files on an EVO.

**What chip is inside the AIPI Lite?**
The unit tested here reports an ESP32-S3 with 16 MB flash and 8 MB PSRAM, which is why standard `esptool` works.

**How do I connect an AIPI Lite to a phone hotspot or a second Wi-Fi?**
See [Adding another Wi-Fi network](#adding-another-wi-fi-network-phone-hotspot). The `add-wifi.py` helper does it over USB.

**How do I go back to the original AIPI firmware?**
See [Going back](#going-back).

**Can I use a custom wake word such as "Hey Jarvis" or "Hey Computer"?**
Not with this build. See [Can I change the wake word?](#can-i-change-the-wake-word)

**Does it speak replies out loud?**
During a live call, yes. Voice-note replies follow your Muse voice setup, as in the official build.

**Is this safe?**
It worked on one device. Flashing always carries risk, which is why the backup step comes first.

## What is in this repository

| Path | What it is |
| --- | --- |
| `bootloader.bin`, `partition-table.bin`, `ota_data_initial.bin`, `muse-gadget.bin` | The four files to flash |
| `SHA256SUMS.txt` | Their SHA-256 checksums |
| `add-wifi.py` | Helper that adds a Wi-Fi network over USB |
| `handsfree.patch` | The only source change made to Meta's SDK |
| `LICENSE`, `NOTICE` | Apache License 2.0 and attribution |

To check a download, run `certutil -hashfile muse-gadget.bin SHA256` and compare with `SHA256SUMS.txt`.

## How it was built

- Source: Meta's `facebookincubator/muse-gadget-sdk`, commit `4420b987bd4281ed007172ad328f53ffcd69f8a4`
- Version string: `99.0.0+handsfree.g4420b987`
- Board profile: AIPI Lite, with the SDK's wake-word overlay
- Added settings: `CONFIG_MUSE_REALTIME_VOICE=y`, `CONFIG_MUSE_WAKEWORD_STARTS_CALL=y`,
  `CONFIG_MUSE_REALTIME_VOICE_IDLE_S=300`, `CONFIG_MUSE_REALTIME_VOICE_MAX_S=7200`,
  `CONFIG_MUSE_REALTIME_VOICE_GREETING=y`
- Patch: `handsfree.patch`. A fresh "Hey Muse" starts a live call instead of recording a voice note.

Credit for the firmware and the "Hey Muse" wake word belongs to Meta's Muse Gadget SDK. This project adds
only the build settings and the small patch above.

## Disclaimer

This software is provided "as is", without warranty of any kind, under the Apache License 2.0. You use it
entirely at your own risk. The authors are not responsible for damaged or unusable devices, lost data,
voided warranties, account problems or any other loss. This is an independent hobby project. It is not
affiliated with, sponsored by or endorsed by Meta or AIPI. Muse, Meta and AIPI are trademarks of their
respective owners. Do not use it in any way that breaks the Muse Gadget SDK Terms or the terms of your
Muse account.

---

*Keywords: AIPI Lite firmware, AIPI Lite Muse, AIPI Lite wake word, AIPI Lite Hey Muse, AIPI Lite hands-free, AIPI Lite hack, AIPI Lite custom firmware, AIPI Lite esptool flash, AIPI Lite ESP32-S3, AIPI Lite hotspot Wi-Fi, AIPI Lite EVO, AIPI XDC, Meta Muse gadget, Muse Gadget SDK, Muse live call.*
