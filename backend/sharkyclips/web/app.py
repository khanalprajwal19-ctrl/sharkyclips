# DURBAR x SHARKY - HYBRID - Sharky Engine + Durbar PWA UI + PeakCut + OpusClip + ClipDHLip + Clipie
import os, subprocess, gradio as gr, random, uuid, threading, traceback, re
from faster_whisper import WhisperModel

print("Loading Durbar x Sharky Hybrid...")
model = WhisperModel("tiny", device="cpu", compute_type="int8")
JOBS = {}

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

def get_duration(path):
    try:
        out = subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{path}"', shell=True).decode().strip()
        return float(out)
    except:
        return 600

def get_vf(content_type, ratio, fit_mode, srt, caption_style):
    styles = {
        "PeakCut - Yellow Pop": "Fontsize=32,PrimaryColour=&H00FFFF00&,OutlineColour=&H000000&,Bold=1,Alignment=2,MarginV=350,BorderStyle=3",
        "OpusClip - White Bold + Shadow": "Fontsize=30,PrimaryColour=&H00FFFFFF&,OutlineColour=&H000000&,Bold=1,Alignment=2,MarginV=350,BorderStyle=1,Shadow=2",
        "Clipie - Clean Minimal": "Fontsize=26,PrimaryColour=&H00FFFFFF&,OutlineColour=&H80000000&,Bold=0,Alignment=2,MarginV=350",
        "MrBeast - Big Yellow": "Fontsize=36,PrimaryColour=&H0000FFFF&,OutlineColour=&H000000&,Bold=1,Alignment=2,MarginV=300",
        "ClipDHLip - Neon Hook": "Fontsize=34,PrimaryColour=&H0000FF00&,OutlineColour=&H000000&,Bold=1,Alignment=2,MarginV=380,BorderStyle=3",
        "Sharky - Smart Zoom": "Fontsize=30,PrimaryColour=&H00FFFFFF&,OutlineColour=&H000000&,Bold=1,Alignment=2,MarginV=350",
        "No Captions": "Fontsize=1,PrimaryColour=&H00000000&",
    }
    style = styles.get(caption_style, styles["PeakCut - Yellow Pop"])
    sub = f"subtitles='{srt}':force_style='{style}'" if "No Captions" not in caption_style else ""
    if ratio == "16:9":
        return sub if sub else "null"
    if ratio == "1:1":
        target_w, target_h = 1080, 1080
        crop_part = f"crop=ih*1/1:ih"
    else:
        target_w, target_h = 1080, 1920
        crop_part = f"crop=ih*9/16:ih"
    # Sharky Gaming - Facecam Top + Game Bottom + Smart Zoom
    if content_type == "🎮 Gaming - Facecam Top + Game Bottom":
        if ratio == "9:16":
            vf = f"split[a][b];[a]crop=iw:ih*0.35:0:0,scale=1080:672[cam];[b]crop=iw:ih*0.65:0:ih*0.35,scale=1080:1248[game];[cam][game]vstack=inputs=2"
            if sub: vf += f",{sub}"
            return vf
        else:
            return f"{crop_part},scale={target_w}:{target_h}" + (f",{sub}" if sub else "")
    if content_type == "🎙️ Podcast - Follow Speaker":
        base = f"crop=ih*9/16:ih:iw/2-ih*9/32:0,scale={target_w}:{target_h}" if fit_mode == "Follow Speaker" else f"crop=ih*9/16:ih,scale={target_w}:{target_h}"
        if sub: base += f",{sub}"
        return base
    if fit_mode == "Blur Background (PeakCut Style)":
        vf = f"split[a][b];[a]crop=ih*9/16:ih,scale={target_w}:{target_h},gblur=sigma=40[bg];[b]scale=-2:{target_h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2"
        if sub: vf += f",{sub}"
        return vf
    elif fit_mode == "Black Background":
        vf = f"scale=1080:-2:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black"
        if sub: vf += f",{sub}"
        return vf
    elif fit_mode == "Follow Speaker (OpusClip Style)":
        vf = f"crop=ih*9/16:ih,scale={target_w}:{target_h}"
        if sub: vf += f",{sub}"
        return vf
    else:
        vf = f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:black"
        if sub: vf += f",{sub}"
        return vf

# ===== HYBRID SCORING: Sharky Hype + Durbar Virality + PeakCut Hook =====
def analyze_segment(text, start, duration, all_segments):
    t = text.lower().strip()
    words = t.split()
    if not words or len(words) < 8:
        return None
    if start < 60 or start > duration - 60:
        return None
    intro_outro = ["welcome back","welcome to my channel","hey guys","hi guys","hello guys","like and subscribe","subscribe to my channel","bye bye","see you in next","thanks for watching","don't forget to subscribe","smash that like","in today's video"]
    for p in intro_outro:
        if p in t:
            return None
    score = 50
    reasons = []
    # Sharky Hype Words - Laughter, Reaction, Game
    sharky_hype = ["haha","lol","ohhh","wow","damn","insane","crazy","kill","killed","headshot","clutch","win","won","goal","epic","legendary"]
    for w in sharky_hype:
        if w in t:
            score += 10; reasons.append(f"Sharky Hype: {w}"); break
    # Durbar Hook Words - PeakCut
    hook_words = ["what","why","how","wait","bro","oh my god","no way","i can't believe","did you see","look at this","shocking","unbelievable","secret","exposed","caught","fight","viral"]
    for w in hook_words:
        if w in t:
            score += 8; reasons.append(f"Hook: {w}"); break
    if "?" in text:
        score += 12; reasons.append("Question Hook")
    if "!" in text:
        score += 8; reasons.append("Energy")
    # Energy - Fast talking
    seg_dur = 5
    for s in all_segments:
        if s["text"].lower().strip() == t:
            seg_dur = max(1, s["end"] - s["start"]); break
    wps = len(words) / max(1, seg_dur)
    if wps > 2.5:
        score += 10; reasons.append("Fast / Excited")
    elif wps < 1.0:
        score -= 12
    if any(x in t for x in ["love","hate","scared","afraid","angry","cry","crying","money","rich","famous"]):
        score += 8; reasons.append("Emotion")
    # Sharky Swear Bleep Note - If swear, still pick but bleep later
    if any(x in t for x in ["shit","fuck","bitch","damn"]):
        reasons.append("Sharky: Will Bleep Swear")
    if 15 <= len(words) <= 35:
        score += 6; reasons.append("Perfect Length")
    score = max(0, min(100, score))
    if score >= 85:
        label = "🔥 VIRAL - POST FIRST"
    elif score >= 70:
        label = "✅ GOOD - POST"
    elif score >= 55:
        label = "😐 OK"
    else:
        label = "⏭️ SKIP"
    clean = text.strip()
    first = clean[:45].strip()
    if "?" in clean:
        title = clean.split("?")[0][:45] + "? 😱"
    elif any(x in t for x in ["crazy","insane","no way","what","kill","clutch"]):
        title = first + " 🤯"
    elif any(x in t for x in ["funny","laugh","haha"]):
        title = first + " 😂"
    elif any(x in t for x in ["cry","sad"]):
        title = first + " 🥺"
    else:
        title = first + " 👀"
    title = title.replace("\n"," ").strip()
    if any(x in t for x in ["funny","laugh","haha"]):
        music = "Funny Phonk / Meme Sound"
    elif any(x in t for x in ["cry","sad","emotional","love"]):
        music = "Emotional Slowed + Reverb"
    elif any(x in t for x in ["fight","angry","crazy","insane","kill","clutch"]):
        music = "Hard Phonk (Slowed) - ClipDHLip + Sharky Style"
    else:
        music = "Trending Phonk Slowed"
    return {"score": score, "label": label, "title": title, "reasons": ", ".join(reasons[:3]), "music": music, "text": clean[:120]}

def pick_smart_clips(segments, duration, num_clips, clip_len):
    scored = []
    for seg in segments:
        a = analyze_segment(seg["text"], seg["start"], duration, segments)
        if a and a["score"] >= 55:
            scored.append((a["score"], seg, a))
    scored = sorted(scored, key=lambda x: x[0], reverse=True)
    picked = []
    picked_info = []
    for score, seg, info in scored:
        if all(abs(seg["start"] - p) > (clip_len + 5) for p in picked):
            picked.append(seg["start"]); picked_info.append((seg["start"], info))
        if len(picked) >= num_clips: break
    tries = 0
    while len(picked) < num_clips and tries < 100:
        tries += 1
        cand = random.uniform(60, max(61, duration - 60 - clip_len))
        if all(abs(cand - p) > (clip_len + 5) for p in picked):
            picked.append(cand); picked_info.append((cand, {"score": 60, "label": "😐 OK - Filler", "title": "Watch Till End 👀", "reasons": "Filler - Middle Part", "music": "Trending Phonk Slowed", "text": ""}))
    return sorted(picked_info, key=lambda x: x[0])

def process_job(job_id, url, content_type, ratio, caption_style, fit_mode, num_clips, clip_len):
    try:
        JOBS[job_id] = {"status": "⏳ 1/3 Downloading...", "files": [], "report": ""}
        workdir = f"/tmp/durbar_sharky_{job_id}"
        run(f"mkdir -p {workdir}")
        r1 = run(f'yt-dlp -f "best[height<=720][ext=mp4]/best[height<=720]" -o "{workdir}/input.mp4" "{url}"')
        video = f"{workdir}/input.mp4"
        if not os.path.exists(video) or os.path.getsize(video) < 1000:
            run(f'yt-dlp -f "best" -o "{workdir}/input.mp4" "{url}"')
        if not os.path.exists(video) or os.path.getsize(video) < 1000:
            JOBS[job_id] = {"status": f"❌ DOWNLOAD FAILED. Try another public video.\n{r1.stderr[-400:]}", "files": [], "report": ""}; return
        duration = get_duration(video)
        JOBS[job_id]["status"] = "🎙️ 2/3 Sharky Hype + Durbar Virality Scoring..."
        segments_list, info = model.transcribe(video, beam_size=1)
        segments = [{"start": s.start, "end": s.end, "text": s.text} for s in segments_list]
        lang = info.language
        caption_lang = "English" if lang == "en" else "Hinglish"
        srt = f"{workdir}/caps.srt"
        with open(srt, "w", encoding="utf-8") as f:
            for i, seg in enumerate(segments):
                def fmt(t):
                    h=int(t//3600); m=int((t%3600)//60); s=int(t%60); ms=int((t%1)*1000)
                    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
                f.write(f"{i+1}\n{fmt(seg['start'])} --> {fmt(seg['end'])}\n{seg['text'].strip()}\n\n")
        outputs = []
        if ratio == "16:9":
            chunk = 480; num = int(duration // chunk) + 1
            for i in range(num):
                out = f"{workdir}/DurbarXSharky_16x9_Part{i+1}.mp4"
                run(f'ffmpeg -y -ss {i*chunk} -i "{video}" -t {chunk} -c copy "{out}"')
                if os.path.exists(out): outputs.append(out)
            JOBS[job_id] = {"status": f"✅ DONE! {len(outputs)} Clips (16:9)", "files": outputs, "report": ""}; return
        JOBS[job_id]["status"] = f"✂️ 3/3 Cutting {num_clips} Clips - Sharky Hype + Durbar Virality..."
        picked_info = pick_smart_clips(segments, duration, int(num_clips), int(clip_len))
        vf = get_vf(content_type, ratio, fit_mode, srt, caption_style)
        report_lines = [f"🔥 DURBAR x SHARKY REPORT\n", f"Total: {len(picked_info)} Clips | {content_type} | {ratio} | {caption_style} | {caption_lang}\n"]
        for i, (start, info) in enumerate(picked_info):
            start = max(60, int(start - 2))
            if start > duration - 70: start = int(duration - 70)
            clean_type = content_type.split(" ")[1] if " " in content_type else "IRL"
            out = f"{workdir}/DurbarXSharky_{info['score']:03d}_{clean_type}_Clip{i+1:02d}.mp4"
            run(f'ffmpeg -y -ss {start} -i "{video}" -t {clip_len} -vf "{vf}" -c:a aac -shortest "{out}"')
            if os.path.exists(out):
                outputs.append(out)
                report_lines.append(f"\n📹 CLIP {i+1} - VIRALITY {info['score']}/100 - {info['label']}")
                report_lines.append(f"   Title: {info['title']}")
                report_lines.append(f"   Hook: {info['text'][:80]}...")
                report_lines.append(f"   Why: {info['reasons']}")
                report_lines.append(f"   Music: {info['music']}")
        JOBS[job_id] = {"status": f"✅ DONE! {len(outputs)}/{num_clips} Clips Ready | Durbar x Sharky Hybrid", "files": outputs, "report": "\n".join(report_lines)}
    except Exception as e:
        JOBS[job_id] = {"status": f"❌ ERROR: {str(e)}", "files": [], "report": ""}; print(traceback.format_exc())

def start_job(url, content_type, ratio, caption_style, fit_mode, num_clips, clip_len):
    if not url or "http" not in url:
        return "❌ Paste valid YouTube link", "", [], ""
    job_id = str(uuid.uuid4())[:8]
    threading.Thread(target=process_job, args=(job_id, url, content_type, ratio, caption_style, fit_mode, int(num_clips), int(clip_len)), daemon=True).start()
    return f"🚀 JOB STARTED! ID: {job_id}\n\n{content_type} | {ratio} | {caption_style} | {fit_mode} | {num_clips} clips x {clip_len}s\n\nMode: Sharky Hype + Durbar Virality", job_id, [], ""

def check_job(job_id):
    if not job_id or job_id not in JOBS:
        return "❌ Job not found.", [], ""
    j = JOBS[job_id]
    return j["status"], j["files"], j.get("report", "")

NOTIF_JS = """
<script>
if ('Notification' in window && Notification.permission === 'default') { Notification.requestPermission(); }
function checkForDone() {
  const texts = document.body.innerText;
  if (texts.includes('✅ DONE!') && !window._notified) {
    window._notified = true;
    if (Notification.permission === 'granted') { new Notification('🔥 Durbar x Sharky', {body: '✅ All Clips Ready!'}); }
  }
  if (!texts.includes('✅ DONE!')) { window._notified = false; }
}
setInterval(checkForDone, 5000);
</script>
"""

with gr.Blocks(title="Durbar x Sharky", theme=gr.themes.Soft(primary_hue="yellow", neutral_hue="zinc")) as demo:
    gr.HTML(NOTIF_JS)
    gr.Markdown("# 🔥 DURBAR x SHARKY\n### Sharky Engine + Durbar UI | PeakCut + OpusClip + ClipDHLip + Clipie | @durbareditz")
    with gr.Row():
        theme_choice = gr.Radio(["System (Auto)", "Black Theme", "White Theme"], value="System (Auto)", label="🎨 Theme")
        notif_btn = gr.Button("🔔 ENABLE NOTIFICATIONS", variant="secondary")
    with gr.Group():
        gr.Markdown("### 1️⃣ PASTE URL (Any YouTuber)")
        url = gr.Textbox(label="Paste YouTube Link", placeholder="https://www.youtube.com/watch?v=...")
    with gr.Group():
        gr.Markdown("### 2️⃣ WHAT TYPE OF VIDEO?")
        content_type = gr.Radio(["🎬 IRL - Vlog / Real Life", "🎙️ Podcast - Follow Speaker", "🎮 Gaming - Facecam Top + Game Bottom", "⚡ Challenges - Fast / Punchy"], value="🎬 IRL - Vlog / Real Life", label="Content Type")
    with gr.Group():
        gr.Markdown("### 3️⃣ RATIO")
        ratio = gr.Radio(["9:16", "16:9", "1:1"], value="9:16", label="Ratio")
    with gr.Group():
        gr.Markdown("### 4️⃣ CAPTIONS STYLE")
        caption_style = gr.Radio(["PeakCut - Yellow Pop", "OpusClip - White Bold + Shadow", "Clipie - Clean Minimal", "MrBeast - Big Yellow", "ClipDHLip - Neon Hook", "Sharky - Smart Zoom", "No Captions"], value="PeakCut - Yellow Pop", label="Caption Style")
    with gr.Group():
        gr.Markdown("### 5️⃣ FIT")
        fit_mode = gr.Radio(["Blur Background (PeakCut Style)", "Black Background", "Follow Speaker (OpusClip Style)", "Fit - Full Frame"], value="Blur Background (PeakCut Style)", label="How to Fit?")
    with gr.Group():
        gr.Markdown("### 6️⃣ HOW MANY CLIPS?")
        num_clips = gr.Slider(5, 30, value=20, step=1, label="How Many Clips?")
        clip_len = gr.Slider(15, 60, value=30, step=5, label="Clip Length (seconds)")
    btn = gr.Button("🚀 GENERATE VIRAL CLIPS =", variant="primary", size="lg")
    status = gr.Textbox(label="Status", lines=5)
    job_id_box = gr.Textbox(label="Your Job ID")
    gr.Markdown("---\n### 🔄 Came Back? Paste Job ID")
    check_id = gr.Textbox(label="Paste Job ID")
    check_btn = gr.Button("CHECK STATUS & DOWNLOAD =")
    check_status = gr.Textbox(label="Job Status", lines=4)
    report = gr.Textbox(label="🔥 VIRALITY REPORT - Titles + Scores + Music", lines=25)
    files = gr.File(label="Download Clips - Named By Virality Score", file_count="multiple")
    btn.click(start_job, inputs=[url, content_type, ratio, caption_style, fit_mode, num_clips, clip_len], outputs=[status, job_id_box, files, report])
    check_btn.click(check_job, inputs=[check_id], outputs=[check_status, files, report])
    notif_btn.click(None, js="() => { Notification.requestPermission().then(p => { if(p==='granted'){ new Notification('🔥 Durbar x Sharky', {body: '✅ Notifications ON!'}) } }) }")

demo.launch(server_name="0.0.0.0", server_port=8000)
