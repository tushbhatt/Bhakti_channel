import datetime as dt, json, os, pathlib, sys
from common import Quota
from agents import write_script, check_script, draw

log_path = pathlib.Path("state/log.json")
log = json.loads(log_path.read_text()) if log_path.exists() else []
publish = os.getenv("PUBLISH") == "true"
today = dt.date.today()
dates = [dt.date.fromisoformat(x["date"]) for x in log]
if publish and (sum((today - d).days < 7 for d in dates) >= 3
                or any((today - d).days < 2 for d in dates)):
    sys.exit(0)

CODES = {"English": "en", "Hindi": "hi", "Tamil": "ta", "Telugu": "te",
         "Bengali": "bn", "Marathi": "mr", "Kannada": "kn"}
def setting(name, default):
    return [v.strip() for v in (os.getenv(name) or default).split(",") if v.strip()]
langs = setting("LANGS", "English")
audiences = setting("AUDIENCES", "elderly,kids")
lang = langs[len(log) % len(langs)]
audience = audiences[(len(log) // len(langs)) % len(audiences)]
caption = os.getenv("CAPTION_LANG") or lang
if lang not in CODES or caption not in CODES: sys.exit("Check the spelling of LANGS / CAPTION_LANG")

done = {x["id"] for x in log}
unused = [s for s in json.loads(pathlib.Path("stories.json").read_text()) if s["id"] not in done]
story = next((s for s in unused if audience != "kids" or s["kids"]), None)
if story is None and unused: story, audience = unused[0], "elderly"
if story is None: sys.exit("No unused stories left in stories.json")

work = pathlib.Path("out"); work.mkdir(exist_ok=True)
try:
    for attempt in range(3):
        try:
            script = write_script(story, [x["opening"] for x in log[-5:]], lang, caption, audience)
            check_script(story, script, lang, audience)
            break
        except ValueError as e:
            if attempt == 2: raise
            print(e)
    images = []
    for i, scene in enumerate(script["scenes"]):
        images.append(work / f"{i}.jpg")
        draw(scene["image"], images[-1])
    from media import render
    video = render(script["scenes"], images, work, lang, caption)
    if publish:
        from upload import upload
        desc = f"{script['description']}\n\nSource: {story['source']}\nMade with AI assistance."
        vid = upload(video, script["title"], desc, CODES[lang], audience == "kids")
        log.append({"id": story["id"], "date": str(today), "video": vid,
                    "opening": script["scenes"][0]["lines"][0]["say"]})
        log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1))
except Quota as e:
    print(e, "- will retry at the next run")
