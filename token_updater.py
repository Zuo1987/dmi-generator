import time
from playwright.sync_api import sync_playwright, TimeoutError

TOKEN_FILE = "token.txt"
PARTSURFER_URL = "https://partsurfer.hp.com/?searchtext={serial}"
TEST_SERIAL = "5CD4495YXA"  # beliebige Seriennummer


def save_token(token: str):
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        f.write(token.strip())

    print("[OK] Token in token.txt gespeichert")
    print(f"[TOKEN] Länge  : {len(token)}")
    print(f"[TOKEN] Preview: {token[:30]}...")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            slow_mo=0
        )

        context = browser.new_context()
        page = context.new_page()

        token_holder = {"token": None}

        # ==========================
        # 🔎 Requests beobachten
        # ==========================
        def handle_request(request):
            auth = request.headers.get("authorization")
            if auth and auth.startswith("Bearer "):
                token_holder["token"] = auth.replace("Bearer ", "")
                print("[TOKEN] Bearer Token abgegriffen")

        page.on("request", handle_request)

        # ==========================
        # 🔎 Direkt die URL mit Seriennummer laden
        # ==========================
        search_url = PARTSURFER_URL.format(serial=TEST_SERIAL)
        print(f"[INFO] Öffne URL: {search_url}")
        page.goto(search_url, wait_until="domcontentloaded")

        # ==========================
        # 🍪 Cookies akzeptieren (optional, bleibt drin)
        # ==========================
        try:
            page.wait_for_selector(
                "button:has-text('Accept'), button:has-text('Agree'), button:has-text('Allow')",
                timeout=8000
            )
            page.click(
                "button:has-text('Accept'), button:has-text('Agree'), button:has-text('Allow')"
            )
            print("[OK] Cookies akzeptiert")
        except TimeoutError:
            print("[INFO] Kein Cookie-Banner gefunden")

        page.wait_for_timeout(1000)

        # ==========================
        # 🔄 Klick + Tab + Enter
        # ==========================
        print("[INFO] Fokus setzen, Tab + Enter...")
        viewport_height = page.viewport_size["height"] if page.viewport_size else 800
        page.mouse.click(50, viewport_height // 3)
        time.sleep(0.2)

        for _ in range(3):
            page.keyboard.press("Tab")
            time.sleep(0.1)

        page.keyboard.press("Enter")
        print("[OK] Suche ausgelöst")

        # ==========================
        # ⏳ Auf Token warten
        # ==========================
        for _ in range(30):
            if token_holder["token"]:
                break
            time.sleep(0.5)

        if not token_holder["token"]:
            print("[FEHLER] Kein Token gefunden!")
        else:
            save_token(token_holder["token"])

        print("[INFO] Browser bleibt 5s offen zur Kontrolle")
        time.sleep(0)
        browser.close()


if __name__ == "__main__":
    main()
