import time
from playwright.sync_api import sync_playwright, TimeoutError

PARTSURFER_URL = "https://partsurfer.hp.com/?searchtext={serial}"
TEST_SERIAL = "5CD4495YXA"  # beliebige Seriennummer


def fetch_token() -> str:
    """
    Holt einen frischen Bearer Token direkt über Playwright
    und gibt ihn als String zurück.
    """

    token_holder = {"token": None}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )

        context = browser.new_context()
        page = context.new_page()

        # --------------------------------------
        # Netzwerk-Requests überwachen
        # --------------------------------------
        def handle_request(request):
            auth = request.headers.get("authorization")
            if auth and auth.startswith("Bearer "):
                token_holder["token"] = auth.replace("Bearer ", "")
                print("[TOKEN] Bearer Token abgegriffen")

        page.on("request", handle_request)

        # --------------------------------------
        # URL öffnen
        # --------------------------------------
        search_url = PARTSURFER_URL.format(serial=TEST_SERIAL)
        print(f"[INFO] Öffne URL: {search_url}")
        page.goto(search_url, wait_until="domcontentloaded")

        # --------------------------------------
        # Cookie Banner
        # --------------------------------------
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

        page.wait_for_timeout(1500)

        # --------------------------------------
        # Suche triggern
        # --------------------------------------
        viewport_height = page.viewport_size["height"] if page.viewport_size else 800
        page.mouse.click(50, viewport_height // 3)

        for _ in range(3):
            page.keyboard.press("Tab")
            time.sleep(0.1)

        page.keyboard.press("Enter")
        print("[OK] Suche ausgelöst")

        # --------------------------------------
        # Auf Token warten
        # --------------------------------------
        for _ in range(30):
            if token_holder["token"]:
                break
            time.sleep(0.5)

        browser.close()

    if not token_holder["token"]:
        raise RuntimeError("Kein Token gefunden!")

    print(f"[TOKEN] Länge: {len(token_holder['token'])}")
    print(f"[TOKEN] Preview: {token_holder['token'][:25]}...")

    return token_holder["token"]
