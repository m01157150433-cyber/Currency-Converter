# Currency Converter

A Windows desktop app for live currency conversion. It supports Chinese / English, common Asian and major world currencies, and a bundled `.exe` so you can run it without installing Python.

## Features

- Real-time conversion using ExchangeRate-API
- Chinese / English language switch
- Amount input with live number validation
- From / to currency lists with flag icons
- One-click swap between source and target currencies
- Success sound after a completed conversion
- Standalone Windows EXE (no Python required)

## Quick start (Windows EXE)

1. Open the `dist` folder.
2. Double-click **currency_converter.exe**.
3. The window opens centered on screen. No Python install is required.

The success sound is bundled inside the EXE. You do not need a separate `success.mp3` next to the file.

**Windows SmartScreen** may warn about an unknown publisher. Choose *Run anyway* if you built or trust this file.

## How to convert

1. Enter an amount (numbers and one decimal point only).
2. Choose the **from** currency (default: USD).
3. Choose the **to** currency (default: CNY).
4. Click **Convert Now** / **立即转换**.
5. The result appears under the button, for example: `100.00 USD = 720.00 CNY`.

Optional:

- Click **⇄** to swap the two currencies.
- Click the language button in the top-right to switch between Chinese and English.

An internet connection is required. Rates are fetched when you convert, not when the app starts.

## Supported currencies

| Code | Currency |
| --- | --- |
| AED | UAE Dirham |
| BDT | Bangladeshi Taka |
| CNY | Chinese Yuan |
| EUR | Euro |
| GBP | British Pound |
| HKD | Hong Kong Dollar |
| IDR | Indonesian Rupiah |
| INR | Indian Rupee |
| JPY | Japanese Yen |
| KRW | South Korean Won |
| MYR | Malaysian Ringgit |
| PHP | Philippine Peso |
| PKR | Pakistani Rupee |
| SGD | Singapore Dollar |
| THB | Thai Baht |
| TWD | New Taiwan Dollar |
| USD | US Dollar |
| VND | Vietnamese Dong |

## Requirements

### Running the EXE

- Windows 10 or later
- Internet access for live rates

### Running from source

- Python 3.12+
- Packages listed in `requirements.txt`

```bash
pip install -r requirements.txt
python currency_converter.py
```

Keep `success.mp3` in the same folder as `currency_converter.py` if you want the conversion sound.

## Build a new EXE

```bash
pyinstaller --noconfirm --clean currency_converter.spec
```

The output is `dist/currency_converter.exe`. The spec file already bundles `success.mp3` and excludes pygame/numpy (those caused a startup crash in earlier builds).

## Project files

| File | Description |
| --- | --- |
| `currency_converter.py` | Main desktop app |
| `currency_converter.spec` | PyInstaller build config |
| `success.mp3` | Conversion success sound |
| `dist/currency_converter.exe` | Standalone app for end users |
| `requirements.txt` | Python packages for source runs |

## API key

Rates come from [ExchangeRate-API](https://www.exchangerate-api.com/). Open `currency_converter.py` and replace `API_KEY` with your own free key if the current one hits its quota.

## Troubleshooting

- **App does not start / old numpy error**: use the rebuilt EXE in `dist/`, or run from source. Do not use a pygame-based build.
- **Conversion failed**: check your internet connection and API key quota.
- **Please enter valid amount**: enter a number such as `100` or `12.50`.
- **No sound**: the EXE already includes `success.mp3`. If you run from source, place `success.mp3` next to the Python file.
- **Windows SmartScreen**: choose *Run anyway* for a local unsigned EXE.

## License

Use and modify this project for personal or internal use.
