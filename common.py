import base64, json, os, pathlib, time, requests

class Quota(Exception): pass

def post(url, **kw):
    for n in range(3):
        r = requests.post(url, timeout=180, **kw)
        if r.ok: return r.json()
        if r.status_code != 429 and r.status_code < 500:
            raise RuntimeError(f"{r.status_code}: {r.text[:300]}")
        time.sleep(30 * (n + 1))
    if r.status_code == 429: raise Quota("free limit reached")
    r.raise_for_status()

def gemini(prompt, image=None):
    parts = [{"text": prompt}]
    if image:
        data = base64.b64encode(pathlib.Path(image).read_bytes()).decode()
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": data}})
    model = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
    r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
             headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
             json={"contents": [{"parts": parts}],
                   "generationConfig": {"responseMimeType": "application/json"}})
    return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
