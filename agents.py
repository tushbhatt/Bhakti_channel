import base64, json, os, pathlib
from common import gemini, post

def write_script(story, recent, lang, caption, audience):
    who = ('children aged 6-10: gentle, playful, a simple good value, nothing frightening, no death or violence'
           if audience == 'kids' else 'elderly listeners: calm and unhurried')
    return gemini(f"""Write a {lang} narration for {who}.
Story: {story['title']}. Source: {story['source']}.
Stay faithful to that source; invent no events or quotations. Simple spoken {lang},
short sentences, 140-170 words, end with a reflection specific to this story.
No sectarian, political, medical or money claims, no fear, no requests to share.
Use a different opening from these: {recent}
Return JSON: {{"title": str ({lang}, under 80 chars), "description": str,
"scenes": [{{"lines": [{{"say": one sentence in {lang}, "show": the same sentence in {caption}}}], "image": str (English visual description)}}]}}
Use 6 scenes.""")

def check_script(story, script, lang, audience):
    v = gemini(f"""You are a strict reviewer, not the writer. Source: {story['source']}.
Reject if any event is not supported by that source, if a deity or community is
disrespected, if there are sectarian, political, medical or money claims, fear or
'share or else' messaging, poor {lang}, or captions that change the meaning.
The audience is {audience}; if kids, also reject anything frightening or violent. If unsure, reject.
Script: {json.dumps(script, ensure_ascii=False)}
Return JSON: {{"pass": bool, "reason": str}}""")
    if v.get("pass") is not True: raise ValueError("script rejected: " + str(v.get("reason")))

def draw(desc, path):
    acct = os.environ["CF_ACCOUNT_ID"]
    prompt = ("Respectful traditional Indian devotional painting, soft warm colours, "
              "modest dress, no text, centred subject. " + desc)
    for _ in range(3):
        r = post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell",
                 headers={"Authorization": "Bearer " + os.environ["CF_API_TOKEN"]},
                 json={"prompt": prompt[:2000], "steps": 4})
        pathlib.Path(path).write_bytes(base64.b64decode(r["result"]["image"]))
        v = gemini("""Check this devotional illustration. Fail for distorted faces or hands,
wrong number of limbs for the figure, text, gore, immodesty or disrespect.
Return JSON: {"pass": bool}""", image=path)
        if v.get("pass") is True: return
    raise ValueError("image failed quality check")
