def extract_img_values(api_response) -> dict:
    wanted_keys = {
        "IMG_DESC1": "kein Wert vorhanden",
        "IMG_DESC2": "kein Wert vorhanden",
        "IMG_DESC3": "kein Wert vorhanden",
        "IMG_DESC4": "kein Wert vorhanden",
        "IMG_BUILDID": "kein Wert vorhanden",
    }

    def recursive_search(obj):
        if isinstance(obj, dict):
            part_number = str(obj.get("part_number", "")).upper()
            description = obj.get("part_description")
            if part_number in wanted_keys and description:
                wanted_keys[part_number] = description
            for value in obj.values():
                recursive_search(value)
        elif isinstance(obj, list):
            for item in obj:
                recursive_search(item)

    # Falls api_response ein JSON-String ist
    if isinstance(api_response, str):
        import json
        try:
            api_response = json.loads(api_response)
        except json.JSONDecodeError:
            return wanted_keys

    recursive_search(api_response)
    return wanted_keys
