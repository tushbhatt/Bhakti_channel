import pathlib, random, subprocess
import numpy as np, soundfile as sf, torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

SPEAKER = {"English": "Divya", "Hindi": "Divya", "Tamil": "Jaya", "Telugu": "Lalitha",
           "Bengali": "Aditi", "Marathi": "Sunita", "Kannada": "Anu"}
FONT = {"Hindi": "Devanagari", "Marathi": "Devanagari", "Tamil": "Tamil",
        "Telugu": "Telugu", "Bengali": "Bengali", "Kannada": "Kannada"}
VOICE = ("{name} speaks slowly and calmly in a warm, clear voice. "
         "The recording is very high quality with no background noise.")
_m = None

def speak(text, lang):
    global _m
    if _m is None:
        name = "ai4bharat/indic-parler-tts"
        model = ParlerTTSForConditionalGeneration.from_pretrained(name)
        _m = (model, AutoTokenizer.from_pretrained(name),
              AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path))
    model, tok, desc_tok = _m
    d, p = desc_tok(VOICE.format(name=SPEAKER[lang]), return_tensors="pt"), tok(text, return_tensors="pt")
    with torch.no_grad():
        a = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                           prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    a = a.cpu().numpy().squeeze()
    sr = model.config.sampling_rate
    if len(a) < sr or np.sqrt(np.mean(a ** 2)) < 0.01: raise ValueError("audio failed quality check")
    return np.concatenate([a, np.zeros(int(sr * 0.5), a.dtype)]), sr

def stamp(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], check=True)

def render(scenes, images, work, lang, caption):
    work = pathlib.Path(work)
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,Bold,BorderStyle,Outline,Alignment,MarginL,MarginR,MarginV
Style: D,FONTNAME,68,&H0000FFFF,&H00000000,1,1,5,2,60,60,300
[Events]
Format: Layer,Start,End,Style,Text
""".replace("FONTNAME", f"Noto Sans {FONT.get(caption, '')}".strip())
    events, audio, clips, t = [], [], [], 0.0
    for i, (scene, img) in enumerate(zip(scenes, images)):
        length = 0.0
        for line in scene["lines"]:
            a, sr = speak(line["say"], lang)
            sec = len(a) / sr
            events.append(f"Dialogue: 0,{stamp(t+length)},{stamp(t+length+sec)},D,{line['show']}")
            audio.append(a); length += sec
        t += length
        clip = work / f"c{i}.mp4"
        ffmpeg("-loop", 1, "-framerate", 25, "-t", f"{length:.3f}", "-i", img, "-filter_complex",
               "split[a][b];[a]scale=1920:1920,crop=1080:1920,boxblur=30[bg];"
               "[b]scale=1080:1080[fg];[bg][fg]overlay=0:360,format=yuv420p",
               "-c:v", "libx264", "-crf", 26, clip)
        clips.append(clip)
    if not 60 <= t <= 130: raise ValueError(f"length {t:.0f}s outside range")
    (work / "subs.ass").write_text(head + "\n".join(events), encoding="utf-8")
    sf.write(work / "voice.wav", np.concatenate(audio), sr)
    (work / "list.txt").write_text("".join(f"file '{c.name}'\n" for c in clips))
    music = list(pathlib.Path("music").glob("*.mp3"))
    extra, mix = [], ["-map", "0:v", "-map", "1:a"]
    vf = f"ass={work}/subs.ass"
    if music:
        extra = ["-stream_loop", -1, "-i", random.choice(music)]
        mix = ["-filter_complex", "[2:a]volume=0.08[m];[1:a][m]amix=duration=first:normalize=0[au]",
               "-map", "0:v", "-map", "[au]"]
    out = work / "final.mp4"
    ffmpeg("-f", "concat", "-safe", 0, "-i", work / "list.txt", "-i", work / "voice.wav", *extra,
           *mix, "-vf", vf, "-c:v", "libx264", "-crf", 26, "-c:a", "aac", "-shortest", out)
    return out
