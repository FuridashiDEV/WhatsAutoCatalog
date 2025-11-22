# WhatsAutoCatalog

Automated WhatsApp Web bot that fetches products from a YML file, creates product cards with price, link, and image, and sends them to groups or individually. Supports scheduled messaging and automatic image attachments.

---

## Features

* Fetches product data from a remote YML file
* Parses product name, price, sizes, URL, and image
* Sends messages to WhatsApp groups or individual chats
* Supports attaching product images automatically
* Scheduled distribution: hourly, daily, or custom intervals
* Handles errors with screenshots for debugging

---

## Requirements

* Python 3.9+
* Google Chrome
* ChromeDriver compatible with your Chrome version
* Python packages:

  * `selenium`
  * `requests`
  * `schedule`
  * `Pillow`
  * `pyperclip`

You can install required packages with:

```bash
pip install selenium requests schedule Pillow pyperclip
```

---

## Configuration

Edit the following variables in the script or load from an `.env` file:

```python
CHROME_DRIVER_PATH = "/path/to/chromedriver"
YML_URL = "https://example.com/products_export.xml"
GROUP_NAME = "Target WhatsApp Group"
QR_CODE_PATH = "/path/to/save/qr_code.png"
MESSAGE_SIGNATURE = "Optional message signature"
```

---

## Usage

1. Ensure ChromeDriver and Chrome are installed.
2. Run the script:

```bash
python whatsapp_bot.py
```

3. Scan the QR code to authorize WhatsApp Web.
4. The bot will automatically fetch products and send messages according to the schedule.
5. Individual and group distribution are handled automatically based on configuration.

---

## Notes

* The bot uses Selenium to control WhatsApp Web.
* Ensure proper internet connection for downloading product images and sending messages.
* Screenshots of errors are saved to `/opt/whatsapp-bot/error_screenshot.png` (or configured path).

---

## License

MIT License.
