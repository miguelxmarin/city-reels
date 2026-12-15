"""Instagram through Composio (Python SDK). No browser, no hosting: the SDK uploads the local video itself.

  python instagram.py connect                      prints a link; open it, approve Instagram, wait for "connected"
  python instagram.py whoami                       shows the connected account
  python instagram.py check  "<caption>"           exits 3 if a post with this caption already exists
  python instagram.py post   <video.mp4> "<caption>"

Reads COMPOSIO_API_KEY from the environment or from ~/CityReels/.env.
Needs an Instagram Business or Creator account (free switch in the Instagram app).
"""
import json, os, sys, pathlib

HOME = pathlib.Path.home() / "CityReels"
USER_ID = "city-reels"


def key():
    k = os.environ.get("COMPOSIO_API_KEY")
    env = HOME / ".env"
    if not k and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("COMPOSIO_API_KEY="):
                k = line.split("=", 1)[1].strip().strip('"')
    if not k:
        sys.exit("No COMPOSIO_API_KEY. Run the setup skill.")
    return k


def client():
    from composio import Composio
    return Composio(
        api_key=key(),
        dangerously_allow_auto_upload_download_files=True,
        file_upload_dirs=[str(HOME)],
    )


def run(c, slug, args):
    r = c.tools.execute(slug=slug, user_id=USER_ID, arguments=args, dangerously_skip_version_check=True)
    if hasattr(r, "model_dump"):
        r = r.model_dump()
    if isinstance(r, dict) and r.get("successful") is False:
        sys.exit(f"{slug} failed: {r.get('error')}")
    return r.get("data", r) if isinstance(r, dict) else r


def connect():
    c = client()
    session = c.create(user_id=USER_ID)
    req = session.authorize("instagram")
    print("OPEN THIS LINK AND APPROVE INSTAGRAM:\n" + req.redirect_url, flush=True)
    req.wait_for_connection(600)
    print("connected")


def recent(c):
    d = run(c, "INSTAGRAM_GET_IG_USER_MEDIA", {"ig_user_id": "me", "fields": "id,caption,permalink,timestamp", "limit": 25})
    return d.get("data", d) if isinstance(d, dict) else d


def check(caption):
    for m in recent(client()) or []:
        if (m.get("caption") or "").strip().lower() == caption.strip().lower():
            print("ALREADY POSTED:", m.get("permalink"))
            sys.exit(3)
    print("not posted yet")


def post(video, caption):
    video = str(pathlib.Path(video).resolve())
    c = client()
    for m in recent(c) or []:  # never double-post
        if (m.get("caption") or "").strip().lower() == caption.strip().lower():
            print("ALREADY POSTED:", m.get("permalink"))
            return
    box = run(c, "INSTAGRAM_POST_IG_USER_MEDIA", {
        "ig_user_id": "me", "media_type": "REELS", "caption": caption,
        "video_file": video, "share_to_feed": True, "thumb_offset": 1500,  # 1.5 s = shot 1, after the title
    })
    cid = box.get("id") or box.get("creation_id")
    pub = run(c, "INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH", {
        "ig_user_id": "me", "creation_id": cid, "max_wait_seconds": 240, "poll_interval_seconds": 5,
    })
    mid = pub.get("id")
    info = run(c, "INSTAGRAM_GET_IG_MEDIA", {"ig_media_id": mid, "fields": "id,caption,permalink,timestamp"})
    print(json.dumps({"media_id": mid, "permalink": info.get("permalink")}))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "connect":
        connect()
    elif cmd == "whoami":
        print(run(client(), "INSTAGRAM_GET_USER_INFO", {"ig_user_id": "me", "fields": "id,username,account_type"}))
    elif cmd == "check":
        check(sys.argv[2])
    elif cmd == "post":
        post(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
