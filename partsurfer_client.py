import requests
from token_updater import fetch_token


class PartSurferClient:
    """
    HP PartSurfer Client
    - Holt Token direkt über fetch_token()
    - Nutzt EIN Token für komplette Queue
    - Auto-Refresh bei 401
    """

    def __init__(self):
        self.token = None

    # --------------------------------------------------
    # Token holen (einmal pro Queue)
    # --------------------------------------------------
    def refresh_token(self):
        print("[TOKEN] Hole neuen Token")
        self.token = fetch_token()

        if not self.token or not self.token.startswith("ey"):
            raise RuntimeError("Ungültiger Token erhalten")

        print(f"[TOKEN] Token erhalten ({len(self.token)} Zeichen)")
        print(f"[TOKEN] Preview: {self.token[:25]}...")

    # --------------------------------------------------
    # Queue-Nutzung
    # --------------------------------------------------
    def search_with_existing_token(self, serial: str, product: str):
        if not self.token:
            raise RuntimeError("Kein Token gesetzt")

        return self._search(serial, product)

    # --------------------------------------------------
    # Interne Anfrage
    # --------------------------------------------------
    def _search(self, serial: str, product: str):
        print("[SEARCH]")
        print(f"  SERIAL : {serial}")
        print(f"  PRODUCT: {product}")

        url = (
            "https://pro-psurf-app.hpcloud.hp.com/"
            f"SerialNumber/GetSerialNumber/{serial}/"
            f"ProductNumber/{product}/country/US/usertype/EXT"
        )

        headers = {
            "Authorization": f"Bearer {self.token}",
            "x-hp-psurf-app-id": "PSURF",
            "x-hp-psurf-country": "US",
            "x-hp-psurf-usertype": "EXT",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=20)

        print(f"[RESPONSE] Status: {response.status_code}")

        # --------------------------------------
        # 401 → Token einmal neu holen
        # --------------------------------------
        if response.status_code == 401:
            print("[TOKEN] 401 – erneuere Token")
            self.refresh_token()
            headers["Authorization"] = f"Bearer {self.token}"
            response = requests.get(url, headers=headers, timeout=20)
            print(f"[RETRY] Status: {response.status_code}")

        response.raise_for_status()
        return response.json()
