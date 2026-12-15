"""City Reels toolbox. Same commands on Windows, macOS and Linux (no bash needed).

  python reel.py doctor                       what's installed / missing (JSON)
  python reel.py install-ffmpeg               ffmpeg + ffprobe into ~/CityReels/bin (no admin, no Homebrew needed)
  python reel.py font                         download the title font (Poppins SemiBold, OFL)
  python reel.py song-start <song.mp3>        best 11.4 s start (seconds) by loudness
  python reel.py fetch <url> <out_file>       download a generated still/clip
  python reel.py sheet <reel_dir>             stills/sheet.jpg from stills/01..07
  python reel.py edit <reel_dir> <City>       the full edit -> final/<slug>_short.mp4 + thumbnail + QA images
  python reel.py verify <video.mp4>           hard spec check (exit 1 on any FAIL)
  python reel.py strip <video.mp4> <out.jpg>  3x7 QA frame strip
  python reel.py schedule on --times 09:00[,18:00] [--days mon,wed,fri]   autopilot via Task Scheduler / launchd
  python reel.py schedule off | status
  python reel.py run-autopilot                what the scheduler runs (headless claude -p, logged)

Locked rules: never speed clips up; grid 55/39/54/52/39/51/51 = 341 frames at 30 fps;
grade first, then the title on frames 0-29.
"""
import json, os, platform, shutil, subprocess, sys, urllib.request, zipfile, array
from pathlib import Path

HOME = Path.home() / "CityReels"
BIN = HOME / "bin"
CONFIG = HOME / "config.json"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
GRID = [55, 39, 54, 52, 39, 51, 51]
STRIP_FRAMES = [3, 27, 51, 58, 74, 90, 97, 121, 144, 151, 174, 196, 203, 219, 235, 242, 264, 286, 293, 315, 337]
EXE = ".exe" if os.name == "nt" else ""
UA = {"User-Agent": "city-reels-setup"}

MAC_FFMPEG = {  # signed static builds (ffmpeg.martin-riedl.de); pinned because the "latest" redirects are unreliable
    "arm64": "https://ffmpeg.martin-riedl.de/download/macos/arm64/1795207104_9.1/{}.zip",
    "x86_64": "https://ffmpeg.martin-riedl.de/download/macos/amd64/1795212433_9.1/{}.zip",
}
WIN_FFMPEG = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
FONT_URL = "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-SemiBold.ttf"


def cfg():
    return json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {}


def save_cfg(**kw):
    HOME.mkdir(parents=True, exist_ok=True)
    c = cfg(); c.update(kw)
    CONFIG.write_text(json.dumps(c, indent=2, ensure_ascii=False), encoding="utf-8")


def tool(name):
    """Path to ffmpeg/ffprobe: our own copy first, then config, then PATH."""
    own = BIN / (name + EXE)
    if own.exists():
        return str(own)
    c = cfg().get(name)
    if c and Path(c).exists():
        return c
    return shutil.which(name)


def ff(*args, cwd=None):
    exe = tool("ffmpeg")
    if not exe:
        sys.exit("ffmpeg missing: run  reel.py install-ffmpeg")
    r = subprocess.run([exe, "-v", "error", "-y", *map(str, args)], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-2000:])


def download(url, out):
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(out, "wb") as f:
        shutil.copyfileobj(r, f)
    return out


# ---------------------------------------------------------------- setup helpers
def doctor():
    def has(mod):
        try:
            __import__(mod); return True
        except Exception:
            return False
    c = cfg()
    fv = None
    if tool("ffmpeg"):
        fv = subprocess.run([tool("ffmpeg"), "-version"], capture_output=True, text=True).stdout.split("\n")[0]
    print(json.dumps({
        "os": platform.system(), "arch": platform.machine(), "python": sys.executable, "python_version": platform.python_version(),
        "ffmpeg": tool("ffmpeg"), "ffmpeg_version": fv, "ffprobe": tool("ffprobe"),
        "pillow": has("PIL"), "composio": has("composio"),
        "font": (HOME / "font.ttf").exists(), "song": bool(c.get("song")) and Path(c.get("song", "")).exists(),
        "composio_key": (HOME / ".env").exists(), "config": c,
    }, indent=2))


def install_ffmpeg():
    BIN.mkdir(parents=True, exist_ok=True)
    system = platform.system()
    if system == "Darwin":
        arch = "arm64" if platform.machine() in ("arm64", "aarch64") else "x86_64"
        try:
            for name in ("ffmpeg", "ffprobe"):
                z = download(MAC_FFMPEG[arch].format(name), BIN / f"{name}.zip")
                with zipfile.ZipFile(z) as zf:
                    zf.extract(name, BIN)
                z.unlink()
                p = BIN / name
                p.chmod(0o755)
                subprocess.run(["xattr", "-d", "com.apple.quarantine", str(p)], capture_output=True)
        except Exception as e:
            if shutil.which("brew"):
                print(f"static download failed ({e}); using Homebrew")
                subprocess.run(["brew", "install", "ffmpeg"], check=True)
            else:
                sys.exit(f"ffmpeg download failed: {e}. Install Homebrew (brew.sh), then run: brew install ffmpeg")
    elif system == "Windows":
        z = download(WIN_FFMPEG, BIN / "ffmpeg.zip")
        with zipfile.ZipFile(z) as zf:
            for m in zf.namelist():
                if m.endswith(("/bin/ffmpeg.exe", "/bin/ffprobe.exe")):
                    (BIN / Path(m).name).write_bytes(zf.read(m))
        z.unlink()
    else:
        if not shutil.which("ffmpeg"):
            sys.exit("Linux: run  sudo apt-get install -y ffmpeg")
    if not tool("ffmpeg") or not tool("ffprobe"):
        sys.exit("ffmpeg still missing")
    save_cfg(ffmpeg=tool("ffmpeg"), ffprobe=tool("ffprobe"))
    print("ffmpeg ready:", tool("ffmpeg"))


def font():
    out = download(FONT_URL, HOME / "font.ttf")
    save_cfg(font=str(out))
    print("font ready:", out)


def song_start(song, length=11.4):
    """Start of the loudest 11.4 s window (the drop, usually). Decodes to 8 kHz mono and sums energy per 0.1 s."""
    exe = tool("ffmpeg")
    raw = subprocess.run([exe, "-v", "error", "-i", str(song), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    a = array.array("h"); a.frombytes(raw[: len(raw) // 2 * 2])
    step = 800  # 0.1 s
    e = [sum(x * x for x in a[i:i + step]) / step for i in range(0, len(a) - step, step)]
    win = int(length * 10)
    if len(e) <= win:
        print(0); return
    best, s, cur = 0, 0, sum(e[:win])
    for i in range(1, len(e) - win):
        cur += e[i + win - 1] - e[i - 1]
        if cur > best:
            best, s = cur, i
    print(round(s / 10, 1))


# ---------------------------------------------------------------- edit + QA
def title_png(text, font_path, out):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1080, 1920
    f = ImageFont.truetype(str(font_path), 42)
    d = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    bb = lambda t: d.textbbox((0, 0), t, font=f, stroke_width=6)
    b = bb(text); tail = " must feel like..."
    lines = [text] if b[2] - b[0] <= W - 216 else [text[: -len(tail)], tail.strip()]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ref = bb("Hgy"); lh = ref[3] - ref[1] + 14; y0 = H * 0.22 - lh * len(lines) / 2
    for k, t in enumerate(lines):
        tb = bb(t); w = tb[2] - tb[0]
        d.text(((W - w) / 2 - tb[0], y0 + k * lh - ref[1]), t, font=f, fill=(255, 255, 255, 255),
               stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im.save(out)


def grade_chain():
    # Last line of CAPCUT_GRADE.txt; the LUT is copied into the work folder and referenced by a relative path
    # (an absolute "C:\..." path breaks the ffmpeg filter syntax on Windows).
    g = (ASSETS / "CAPCUT_GRADE.txt").read_text(encoding="utf-8").strip().splitlines()[-1]
    return g.replace("/workspace/city-shorts/luts/city_reels_grade.cube", "tmp/grade.cube")


def edit(reel_dir, city):
    c = cfg()
    d = Path(reel_dir).expanduser().resolve()
    slug = d.name
    song, fnt, start = c.get("song"), c.get("font", str(HOME / "font.ttf")), c.get("song_start", 0)
    if not song or not Path(song).exists():  # default: the bundled track, cut to this exact beat grid
        song, start = str(ASSETS / "song.mp3"), 0
    tmp = d / "tmp"; (d / "final" / "qa").mkdir(parents=True, exist_ok=True); tmp.mkdir(exist_ok=True)
    shutil.copy(ASSETS / "city_reels_grade.cube", tmp / "grade.cube")
    text = f"how {city} must feel like..."
    title_png(text, fnt, d / "final" / "title_overlay.png")

    vf = "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1"
    lst = []
    for i, n in enumerate(GRID, 1):
        src = d / "clips" / f"{i:02d}_raw.mp4"
        if not src.exists():
            sys.exit(f"missing {src}")
        ff("-i", src, "-map", "0:v:0", "-an", "-vf", vf, "-frames:v", n, "-pix_fmt", "yuv420p",
           "-c:v", "libx264", "-crf", 12, "-r", 30, tmp / f"{i:02d}.mp4")
        lst.append(f"file '{i:02d}.mp4'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n", encoding="utf-8")
    ff("-f", "concat", "-safe", 0, "-i", "list.txt", "-c", "copy", "cat.mp4", cwd=tmp)

    g = grade_chain()
    out = f"final/{slug}_short.mp4"
    ff("-i", "tmp/cat.mp4", "-i", "final/title_overlay.png", "-ss", start, "-i", song,
       "-filter_complex", f"[0:v]format=gbrp,{g},format=yuv420p[g];[g][1:v]overlay=0:0:enable='lt(n,30)',fps=30[v]",
       "-map", "[v]", "-map", "2:a", "-af", "afade=t=out:st=11.167:d=0.2", "-frames:v", 341, "-t", 11.3667,
       "-c:v", "libx264", "-crf", 17, "-preset", "medium", "-pix_fmt", "yuv420p", "-r", 30,
       "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", out, cwd=d)

    s1 = next(iter(sorted((d / "stills").glob("01.*"))), None)
    if s1:
        ff("-i", s1, "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,format=gbrp,{g},format=rgb24",
           "-frames:v", 1, "-q:v", 2, f"final/{slug}_thumbnail.jpg", cwd=d)
    ff("-i", out, "-vf", r"select=eq(n\,10)", "-frames:v", 1, "-q:v", 2, "final/qa/frame010.jpg", cwd=d)
    strip(d / out, d / "final" / "qa" / "sheet.jpg")
    shutil.rmtree(tmp, ignore_errors=True)
    print("done:", d / out)


def verify(video):
    exe = tool("ffprobe")
    if not exe:
        sys.exit("ffprobe missing: run  reel.py install-ffmpeg")
    q = lambda *a: subprocess.run([exe, "-v", "error", *a, "-of", "json", str(video)], capture_output=True, text=True).stdout
    v = json.loads(q("-count_frames", "-select_streams", "v:0", "-show_entries",
                     "stream=codec_name,width,height,r_frame_rate,nb_read_frames"))["streams"][0]
    a = json.loads(q("-select_streams", "a:0", "-show_entries", "stream=codec_name"))["streams"]
    checks = [("video codec", v.get("codec_name"), "h264"), ("size", f"{v.get('width')}x{v.get('height')}", "1080x1920"),
              ("fps", v.get("r_frame_rate"), "30/1"), ("frames", str(v.get("nb_read_frames")), "341"),
              ("audio codec", a[0]["codec_name"] if a else "none", "aac")]
    fail = False
    for name, got, want in checks:
        ok = got == want; fail |= not ok
        print(("PASS" if ok else "FAIL"), f"{name}: {got}" + ("" if ok else f" (want {want})"))
    sys.exit(1 if fail else 0)


def strip(video, out):
    sel = "+".join(rf"eq(n\,{n})" for n in STRIP_FRAMES)
    ff("-i", video, "-vf", f"select='{sel}',scale=270:480,tile=3x7", "-frames:v", 1, "-q:v", 2, out)
    print("wrote", out)


def sheet(reel_dir):
    d = Path(reel_dir).expanduser()
    files = [next(iter(sorted((d / "stills").glob(f"{i:02d}.*"))), None) for i in range(1, 8)]
    files = [f for f in files if f]
    args = []
    for f in files:
        args += ["-i", f]
    chain = "".join(f"[{i}:v]scale=270:480:force_original_aspect_ratio=increase,crop=270:480[s{i}];" for i in range(len(files)))
    chain += "".join(f"[s{i}]" for i in range(len(files))) + f"hstack=inputs={len(files)}[o]"
    ff(*args, "-filter_complex", chain, "-map", "[o]", "-frames:v", 1, "-q:v", 2, d / "stills" / "sheet.jpg")
    print("wrote", d / "stills" / "sheet.jpg")


# ---------------------------------------------------------------- autopilot schedule (OS scheduler, no desktop app needed)
TASK = "CityReels Autopilot"
PLIST = Path.home() / "Library" / "LaunchAgents" / "com.cityreels.autopilot.plist"
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def find_claude():
    c = shutil.which("claude")
    if not c:
        for p in (Path.home() / ".local" / "bin" / ("claude" + EXE), Path.home() / ".claude" / "local" / ("claude" + EXE)):
            if p.exists():
                c = str(p); break
    if not c:
        sys.exit("claude not found on PATH")
    return c


def run_autopilot():
    """What the scheduler runs: one headless Claude Code run of the autopilot skill, logged."""
    import datetime
    c = cfg()
    claude = c.get("claude") or find_claude()
    log = HOME / "autopilot-run.log"
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n=== {datetime.datetime.now().isoformat(timespec='seconds')} ===\n"); f.flush()
        try:
            r = subprocess.run([claude, "-p", "/city-reels:autopilot"], cwd=HOME, stdout=f, stderr=subprocess.STDOUT,
                               timeout=3 * 3600)
            f.write(f"exit {r.returncode}\n")
        except subprocess.TimeoutExpired:
            f.write("stopped after 3 h\n")


def schedule(args):
    """schedule on --times 09:00[,18:00] [--days mon,wed,fri] | schedule off | schedule status"""
    sub = args[0] if args else "status"
    opts = dict(zip(args[1::2], args[2::2]))
    times = [t.strip() for t in opts.get("--times", "09:00").split(",")]
    days = [d.strip().lower()[:3] for d in opts.get("--days", "").split(",") if d.strip()]
    py = Path(sys.executable)
    me = str(Path(__file__).resolve())
    system = platform.system()

    if sub == "on":
        save_cfg(claude=find_claude(), schedule_times=times, schedule_days=days or "daily")
    if system == "Windows":
        pyw = py.with_name("pythonw.exe")  # no console window popping up
        pyw = pyw if pyw.exists() else py
        if sub == "on":
            trig = []
            for t in times:
                h, m = map(int, t.split(":"))
                at = f"(Get-Date -Hour {h} -Minute {m} -Second 0)"
                if days:
                    names = ",".join(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"][DAYS.index(d)] for d in days)
                    trig.append(f"New-ScheduledTaskTrigger -Weekly -DaysOfWeek {names} -At {at}")
                else:
                    trig.append(f"New-ScheduledTaskTrigger -Daily -At {at}")
            q = lambda x: str(x).replace("'", "''")  # PowerShell single-quote escape
            ps = (f"$a=New-ScheduledTaskAction -Execute '{q(pyw)}' -Argument '\"{q(me)}\" run-autopilot' -WorkingDirectory '{q(HOME)}';"
                  f"$t=@({','.join('(' + x + ')' for x in trig)});"
                  "$s=New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 3);"
                  f"Register-ScheduledTask -TaskName '{TASK}' -Action $a -Trigger $t -Settings $s -Force | Out-Null")
        elif sub == "off":
            ps = f"Unregister-ScheduledTask -TaskName '{TASK}' -Confirm:$false"
        else:
            ps = (f"$t=Get-ScheduledTask -TaskName '{TASK}' -ErrorAction SilentlyContinue; if($t){{'on, next run: ' + ($t | Get-ScheduledTaskInfo).NextRunTime}} else {{'off'}}")
        r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip()
        if r.returncode and sub != "status":
            sys.exit(out)
        print(out or f"schedule {sub}: ok")
    elif system == "Darwin":
        uid = str(os.getuid())
        if sub == "on":
            ints = []
            for t in times:
                h, m = map(int, t.split(":"))
                for d in (days or [None]):
                    e = f"<dict><key>Hour</key><integer>{h}</integer><key>Minute</key><integer>{m}</integer>"
                    if d:
                        e += f"<key>Weekday</key><integer>{(DAYS.index(d) + 1) % 7}</integer>"
                    ints.append(e + "</dict>")
            PLIST.parent.mkdir(parents=True, exist_ok=True)
            PLIST.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.cityreels.autopilot</string>
<key>ProgramArguments</key><array><string>{py}</string><string>{me}</string><string>run-autopilot</string></array>
<key>WorkingDirectory</key><string>{HOME}</string>
<key>StartCalendarInterval</key><array>{''.join(ints)}</array>
</dict></plist>
""", encoding="utf-8")
            subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(PLIST)], capture_output=True)
            r = subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(PLIST)], capture_output=True, text=True)
            if r.returncode:
                sys.exit(r.stderr)
            print("schedule on: ok (missed runs while asleep start when the Mac wakes)")
        elif sub == "off":
            subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(PLIST)], capture_output=True)
            PLIST.unlink(missing_ok=True)
            print("schedule off: ok")
        else:
            r = subprocess.run(["launchctl", "print", f"gui/{uid}/com.cityreels.autopilot"], capture_output=True, text=True)
            print("on" if r.returncode == 0 else "off", cfg().get("schedule_times"), cfg().get("schedule_days"))
    else:
        sys.exit("Linux: add a cron line:  0 9 * * * " + f'"{py}" "{me}" run-autopilot')


if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {
        "doctor": lambda: doctor(), "install-ffmpeg": lambda: install_ffmpeg(), "font": lambda: font(),
        "song-start": lambda: song_start(a[1]), "fetch": lambda: print(download(a[1], a[2])),
        "sheet": lambda: sheet(a[1]), "edit": lambda: edit(a[1], " ".join(a[2:])),
        "verify": lambda: verify(a[1]), "strip": lambda: strip(a[1], a[2]),
        "schedule": lambda: schedule(a[1:]), "run-autopilot": lambda: run_autopilot(),
    }
    if not a or a[0] not in cmds:
        print(__doc__); sys.exit(0 if not a else 2)
    cmds[a[0]]()
