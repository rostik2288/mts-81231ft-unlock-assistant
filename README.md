# MTS 81231FT Unlock Assistant

A small Windows-friendly desktop helper for the MTS 81231FT (F232E) USB LTE modem.

**This is an assistant for the modem's official NCK unlock flow, not an NCK generator.** The device uses a unique network-unlock code associated with its IMEI. This application does not calculate, guess, brute-force, or submit codes. It validates the IMEI locally, checks whether the modem's local web service is reachable, and opens the modem's web interface so the owner can enter a legitimately obtained code in the modem itself.

## Features

- Local IMEI format and Luhn-check-digit validation.
- Reachability check for the modem's local HTTP web interface.
- Opens the modem's web interface in the default browser.
- Accepts only private/link-local IPv4 addresses to avoid sending device data to arbitrary public hosts.
- No account, telemetry, external API, firmware flashing, or persistent storage.
- Unit tests for IMEI validation and address handling.

## Requirements

- Windows 10/11 (also runs on other desktop systems with Python and Tkinter).
- Python 3.10 or later.
- Modem connected over USB or its Wi-Fi network.

No third-party Python packages are needed to run from source.

## Run from source

```powershell
py -3 src\unlock_assistant.py
```

Or double-click `run_windows.bat`.

## Build a standalone Windows executable

```powershell
py -3 -m pip install --upgrade pyinstaller
py -3 -m PyInstaller --onefile --windowed --name MTS81231FTUnlockAssistant src\unlock_assistant.py
```

The executable will be created in `dist/`.

## Usage

1. Connect the 81231FT modem and connect the computer to the modem (USB networking or its Wi-Fi network).
2. Open the application. The default local address is `192.168.1.1`; adjust it only if your device uses another private IPv4 address.
3. Click **Проверить** to test whether an HTTP service responds.
4. Enter the modem's 15-digit IMEI and click **Проверить IMEI**. The IMEI is checked locally and is not transmitted.
5. Obtain the correct NCK for this exact device/IMEI from the carrier or a legitimate unlock-code provider.
6. Insert a SIM from another operator, click **Открыть панель**, sign in to the modem's web interface, and enter the NCK in the modem's own network-unlock prompt.
7. Configure the new operator's APN in the modem interface if required.

A successful HTTP check only means the local web service answered. It does **not** prove that the modem is network-locked or unlocked.

## Important safety notes

- Do not guess or repeatedly test NCK values. A wrong code can consume one of the modem's limited attempts.
- Do not use an unlock code generated for another IMEI or another modem model.
- A factory reset may cause the device to request the network-unlock code again.
- The application deliberately does not automate NCK submission because the device's exact firmware and form behavior have not been independently verified. Entering the code manually in the modem's own interface avoids accidental repeat submissions.
- This project does not modify IMEI, bypass SIM/account restrictions, flash firmware, or alter modem identity.

## Development

Run tests:

```powershell
py -3 -m unittest discover -s tests -v
```

## Device references

- [3Ginfo: MTS 81231FT specifications and NCK unlock procedure](https://3ginfo.ru/page331.html)
- [MTS support: USB modem and router user guides](https://support.mts.ru/mts_mobilnyy_internet/nastroiki-mobilnogo-interneta/rukovodstvo-polzovatelya-dlya-usb-modemov-i-routerov-mts)
- [Keenetic: supported USB modems (81231FT / WeWins)](https://support.keenetic.com/carrier/kn-1721/en/22851-list-of-supported-4g-3g-usb-modems.html)

## License

MIT. See [LICENSE](LICENSE).
