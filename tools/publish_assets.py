
# publish_assets.py - copy files into the synced repo and push them to GitHub (runs git in the background)
import os, shutil, subprocess, time
REPO = r"C:\Users\mudas\Documents\blender-shorts-assets"
GIT = r"C:\Program Files\Git\cmd\git.exe"
LIMIT = 95 * 1024 * 1024          # GitHub rejects files over 100 MB

def publish(files, subdir, message, wait=120):
    """files: list of paths on this PC; subdir: folder inside the repo (e.g. 'backgrounds/airplane-window')."""
    dst = os.path.join(REPO, *subdir.split("/")); os.makedirs(dst, exist_ok=True)
    copied, skipped = [], []
    for f in files:
        if not os.path.isfile(f): skipped.append((f, "missing")); continue
        if os.path.getsize(f) > LIMIT: skipped.append((f, "over 95 MB")); continue
        shutil.copy2(f, os.path.join(dst, os.path.basename(f))); copied.append(os.path.basename(f))
    log = os.path.join(REPO, "..", "publish_last.log"); log = os.path.abspath(log)
    msg = message.replace('"', "'")
    g = f'"{GIT}" -C "{REPO}"'
    cmd = f'{g} add -A & {g} commit -m "{msg}" & {g} pull --rebase --autostash & {g} push origin HEAD & echo PUBLISH_FINISHED'
    with open(log, "w") as fh:
        subprocess.Popen(cmd, shell=True, stdout=fh, stderr=subprocess.STDOUT, creationflags=0x00000008 | 0x00000200)
    t0 = time.time(); out = ""
    while time.time() - t0 < wait:
        time.sleep(3); out = open(log, errors="ignore").read()
        if "PUBLISH_FINISHED" in out: break
    ok = "PUBLISH_FINISHED" in out and "error" not in out.lower() and "fatal" not in out.lower()
    return {"ok": ok, "copied": copied, "skipped": skipped, "finished": "PUBLISH_FINISHED" in out, "log": out[-600:]}
