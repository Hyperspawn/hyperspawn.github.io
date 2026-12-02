"""Collect the live Hyperspawn org state for the map: public repositories, commits since the public release work
began, tags, releases, file counts, and the Hugging Face datasets and models. Needs the GitHub CLI (gh) and
huggingface_hub. Private repositories are left out entirely. Output: src/org_state.json (not committed)."""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent / "org_state.json"
SINCE = "2026-11-28T00:00:00Z"
FIELDS = ("name,visibility,isFork,description,pushedAt,createdAt,diskUsage,stargazerCount,forkCount,primaryLanguage,"
          "url,parent,defaultBranchRef,repositoryTopics")
_r = subprocess.run(["gh", "repo", "list", "Hyperspawn", "--limit", "300", "--json", FIELDS],
                    capture_output=True, text=True, encoding="utf-8", check=True)
live = [r for r in json.loads(_r.stdout) if r["visibility"] == "PUBLIC"]


def gh(path):
    r = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        return None
    txt = r.stdout.strip()
    # --paginate concatenates JSON arrays: "][" -> ","
    txt = txt.replace("]\n[", ",").replace("][", ",")
    try:
        return json.loads(txt)
    except Exception:
        return None


def one(repo):
    n = repo["name"]
    if repo["visibility"] != "PUBLIC":
        return n, None
    br = (repo.get("defaultBranchRef") or {}).get("name") or "main"
    commits = gh(f"repos/Hyperspawn/{n}/commits?since={SINCE}&sha={br}&per_page=100") or []

    tags = gh(f"repos/Hyperspawn/{n}/tags?per_page=100") or []
    rels = gh(f"repos/Hyperspawn/{n}/releases?per_page=20") or []
    tree = gh(f"repos/Hyperspawn/{n}/git/trees/{br}?recursive=1")
    files = [t for t in (tree or {}).get("tree", []) if t.get("type") == "blob"]
    top = sorted({t["path"].split("/")[0] + ("/" if "/" in t["path"] else "") for t in files})
    exts = {}
    for t in files:
        e = t["path"].rsplit(".", 1)[-1].lower() if "." in t["path"].rsplit("/", 1)[-1] else ""
        exts[e] = exts.get(e, 0) + 1
    has = {k: any(t["path"] == k for t in files) for k in ("data_manifest.json", "tools/fetch_data.py", "LICENSE", "LICENSE.polyform", "LICENSE-ASSETS", "README.md")}
    old_lic = sorted(t["path"] for t in files if t["path"].startswith("LICENSE-") and t["path"] != "LICENSE-ASSETS")
    return n, {
        "branch": br,
        "commits": [{"sha": c["sha"][:7], "date": c["commit"]["author"]["date"], "msg": c["commit"]["message"].split("\n")[0][:160]} for c in commits],
        "tags": [t["name"] for t in tags],
        "releases": [{"tag": r["tag_name"], "name": r["name"], "date": r["published_at"], "assets": [a["name"] for a in r.get("assets", [])]} for r in rels],
        "n_files": len(files),
        "top": top[:60],
        "exts": dict(sorted(exts.items(), key=lambda kv: -kv[1])[:8]),
        "has": has,
        "old_licences": old_lic,
    }


with ThreadPoolExecutor(6) as ex:
    res = dict(ex.map(one, live))

hf = {}
try:
    from huggingface_hub import HfApi

    api = HfApi()
    for kind, lister in (("dataset", api.list_datasets), ("model", api.list_models)):
        for it in lister(author="Hyperspawn", full=True):
            info = (api.dataset_info if kind == "dataset" else api.model_info)(it.id, files_metadata=True)
            sib = info.siblings or []
            hf[it.id] = {"kind": kind, "files": len(sib), "bytes": sum((s.size or 0) for s in sib),
                         "private": bool(info.private), "modified": str(info.last_modified)[:10],
                         "top": sorted({s.rfilename.split("/")[0] for s in sib})[:30]}
except Exception as e:  # noqa: BLE001
    hf["_error"] = repr(e)

OUT.write_text(json.dumps({"live": live, "repos": res, "hf": hf}, indent=1), encoding="utf-8")
print("ok", len(res), "repos;", len(hf), "hf")
for k, v in hf.items():
    print(k, v if k == "_error" else (v["kind"], v["files"], round(v["bytes"] / 2**30, 2), "GB", "private" if v["private"] else "public"))
