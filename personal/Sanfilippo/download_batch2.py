#!/usr/bin/env python3
"""
Script per scaricare i transcript dei video 21-60 di antirez.
Lanciare quando il rate limit YouTube e scaduto (qualche ora):

    cd vault/outputs/antirez-transcripts
    python3 download_batch2.py

Se funziona, tutti i .txt vengono creati e il manifest aggiornato.
"""

from youtube_transcript_api import YouTubeTranscriptApi
import json, time, sys

api = YouTubeTranscriptApi()

VIDEOS = [
    ("97FV7kvG-s8", "Understanding Secure Authentication (aka: How to Avoid DJI Mistakes)"),
    ("94hDVOGiAvw", "The Hypocrisy of Distillation and Harry Potter as Fallacious Evidence of Copyright Infringement"),
    ("TaX7k6B_mnA", "The Chinese question"),
    ("k2bvZnXGzJc", "Biology and cosmology cannot ignore modern AI"),
    ("ypeeABT8Vz0", "Deepseek v4 could be a blow to the heart of American AI sustainability"),
    ("0IOASo6hodM", "Local inference is not the goal of open models"),
    ("id9QG-mQSOo", "Automatic programming fatigue"),
    ("5zUA19xynu8", "On being a mentor, finding one, and growing up alone"),
    ("zk85BCt3chg", "How does a speech transcription model actually work?"),
    ("OcnnubI5QKk", "A few words about OpenClaw"),
    ("0buzDrn0aIY", "I don't think specs will replace code, however..."),
    ("6mvq4kVkwzc", "Aren't juniors maturing into seniors because of AI? Maybe it's more complicated than that."),
    ("hvFVkPHfj60", "Claude Code writes a C compiler. Between marketing, hype, and hatred for the machine"),
    ("yFa1BHzkzn8", "Anthropic's paper on AI and skills, and a field trial of flux2.c"),
    ("n3rdoQnN7Co", "Kimi K2.5 (bonus point: Open Weights e Open Source?)"),
    ("nOT_uZyIB2I", "Maybe programmers will work more, not less, with AI"),
    ("5CJwFxSiNPg", "The Mr. RIP Case"),
    ("JR0agWj8HMY", "Software will eat the world (even more)"),
    ("YOD3l69B8iw", "VLOG from January 21, 2026"),
    ("_3yDPloSXwY", "How much will the AI of the future cost?"),
    ("vv3Xs1c2pWI", "Open Source Repentants (Because of AI)"),
    ("ify61yJYVec", "Neural networks as a proof of concept for traditional algorithms"),
    ("TJ6ruN-o0PA", "The (really) decisive trick for working with coding agents"),
    ("VG0U77M_8Kg", "Mister Farmer's Oranges"),
    ("Sz_BHjIgQo8", "What have we lost now that AI programs for us?"),
    ("VM5MjVALMGc", "What I think of the modern web (still on Tailwind)"),
    ("D1U3uCe-kok", "Learning C, Lesson 30: Evolving an Image for the ZX Spectrum (Part 1)"),
    ("zvN34ETmWuo", "Universal income is inevitable"),
    ("cVscoU2zd88", "The Tailwind (not Tailwing!) Question"),
    ("TlUd-A55pLs", "People who resist AI"),
    ("pRRxi2V-B4k", "Talent (in programming) in the age of AI"),
    ("Dbf__V0yJJ8", "What made coding agents finally effective?"),
    ("cvUWzqiemx8", "Coding Agent: Where Are We Now? With an Intro to the Chaos Computer Club."),
    ("bLFQOMjtB9k", "My new Dell Latitude 7420"),
    ("5v9kQKrACg8", "Disclosure: Modern Artificial Intelligence, Spadafora, December 6, 2025"),
    ("wflMY8KziBI", "vlog of December 31, 2025"),
    ("-u_-5cG6pTQ", "Channel Stats, Updated at the End of 2025"),
    ("NyzGqn4m9Bc", "Are AIs always right? Let's take a test."),
    ("KGlkNmKLEWs", "People ask AI everything: because they have no choice"),
    ("S1uKhBd72oI", "Reflections on AI at the end of 2025"),
]

def fetch_transcript(vid_id):
    """Try manual Italian, then auto-generated Italian."""
    transcripts = api.list(vid_id)
    # Prefer manual Italian
    for t in transcripts:
        if t.language_code == 'it' and not t.is_generated:
            return t.fetch()
    # Fallback auto-generated
    for t in transcripts:
        if t.language_code == 'it' and t.is_generated:
            return t.fetch()
    # Any available
    for t in transcripts:
        return t.fetch()
    return None

results = {}
ok = 0

for i, (vid_id, title) in enumerate(VIDEOS):
    txt_file = f"{vid_id}.txt"

    try:
        result = fetch_transcript(vid_id)
        if result:
            text = "\n".join([s.text for s in result])
            with open(txt_file, 'w') as f:
                f.write(f"# {title}\n# Video ID: {vid_id}\n# URL: https://youtube.com/watch?v={vid_id}\n\n{text}")
            results[vid_id] = {"title": title, "status": "OK", "chars": len(text)}
            ok += 1
            print(f"OK ({i+1}/40): {title[:60]} ({len(text)} chars)")
        else:
            results[vid_id] = {"title": title, "status": "NO_TRANSCRIPT"}
            print(f"SKIP ({i+1}/40): {title[:60]}")
    except Exception as e:
        err_name = type(e).__name__
        if "IpBlocked" in err_name or "RequestBlocked" in err_name:
            print(f"\nIP ancora bloccato. Riprova piu tardi.")
            sys.exit(1)
        results[vid_id] = {"title": title, "status": f"ERR: {str(e)[:80]}"}
        print(f"ERR ({i+1}/40): {title[:60]}")

    time.sleep(1.5)  # Gentle rate limiting

with open("_manifest_batch2.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"\nDone: {ok}/{len(VIDEOS)} transcripts saved")
if ok == len(VIDEOS):
    print("\nTutti scaricati! Ora chiedi a Claude di fare il report parte 2.")
