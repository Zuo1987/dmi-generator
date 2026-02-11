import subprocess
import requests
import os

TOKEN_FILE = "token.txt"


class PartSurferClient:
    """
    Client für HP PartSurfer
    - Token wird extern via token_updater.py erzeugt
    - Token wird einmal gelesen und für mehrere Requests genutzt
    """

    def _refresh_token(self):
        print("[TOKEN] Aktualisiere Token via token_updater.py")
        subprocess.run(
            ["python", "token_updater.py"],
            check=True
        )

    def _read_token(self) -> str:
        if not os.path.exists(TOKEN_FILE):
            raise RuntimeError("token.txt nicht gefunden")

        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            token = f.read().strip()

        if not token.startswith("ey"):
            raise RuntimeError("Ungültiger Token in token.txt")

        print(f"[TOKEN] Token gelesen ({len(token)} Zeichen)")
        print(f"[TOKEN] Vorschau: {token[:25]}...")

        return token

    # --------------------------------------------------
    # Einzelabfrage (wie früher)
    # --------------------------------------------------
    def search(self, serial: str, product: str):
        self._refresh_token()
        token = self._read_token()
        return self.search_with_token(serial, product, token)

    # --------------------------------------------------
    # Queue-fähige Abfrage (Token wird übergeben)
    # --------------------------------------------------
    def search_with_token(self, serial: str, product: str, token: str):
        print("[SEARCH]")
        print(f"  SERIAL : {serial}")
        print(f"  PRODUCT: {product}")

        url = (
            "https://pro-psurf-app.hpcloud.hp.com/"
            f"SerialNumber/GetSerialNumber/{serial}/"
            f"ProductNumber/{product}/country/US/usertype/EXT"
        )

        print("[REQUEST] URL:")
        print(url)

        headers = {
            "Authorization": f"Bearer {token}",
            "x-hp-psurf-app-id": "PSURF",
            "x-hp-psurf-country": "US",
            "x-hp-psurf-usertype": "EXT",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=20)

        print(f"[RESPONSE] Status: {response.status_code}")

        if response.status_code == 401:
            raise RuntimeError("401 Unauthorized – Token ungültig oder abgelaufen")

        response.raise_for_status()
        return response.json()
