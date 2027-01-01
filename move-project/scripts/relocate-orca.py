#!/usr/bin/env python3
"""把 Orca 專案的登記位置從舊路徑換成新路徑，專案 ID、對話和分頁都保留。

用法：
  relocate-orca.py <舊> <新>          只在副本上試跑，不動 Orca
  relocate-orca.py <舊> <新> --apply  關閉 Orca、備份、正式修改、重開（要在 Orca 以外的終端機執行）

新路徑若已另外登記成一個專案，會併進舊專案。舊登記若已被移除，就把留下的對話接到新專案。
格式不如預期就停下，不寫入。
"""
import hashlib, json, os, shutil, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path

ORCA = Path.home() / "Library/Application Support/orca"
PROFILE = ORCA / "profiles/local-default/profile-state.db"
CHATS = ORCA / "agent-session-domain.db"
# 分頁清單會合併；其他欄位以舊專案的值為準
LISTS = {"tabsByWorktree", "openFilesByWorktree", "browserTabsByWorktree", "unifiedTabs",
         "clientHostedBrowserPagesByWorktree"}

sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def check(ok, msg):
    if not ok:
        raise SystemExit("停止，沒有寫入：" + msg)


def assemble(rows):
    """照 Orca 的方式把分段組回整份文件，用來算合計雜湊。"""
    root = {}
    for key, payload in rows:
        *parents, last = json.loads(key)
        node = root
        for p in parents:
            node = node.setdefault(p, {})
        node[last] = (payload,)

    def ser(n):
        if isinstance(n, tuple):
            return n[0]
        ints = sorted((k for k in n if k.isdigit() and str(int(k)) == k), key=int)
        return "{" + ",".join(dump(k) + ":" + ser(n[k]) for k in ints + [k for k in n if k not in ints]) + "}"
    return ser(root)


class Move:
    def __init__(self, old, new, repos, workspaces):
        self.old, self.new = old, new
        olds, news = ([r["id"] for r in repos if r["path"] == p] for p in (old, new))
        orphans = sorted({w.split("::")[0] for w in workspaces if w.endswith("::" + old)} - {r["id"] for r in repos})
        check(len(olds) <= 1 and len(news) <= 1 and olds + news, f"登記數量不對：舊 {len(olds)} 筆、新 {len(news)} 筆")
        check(olds or orphans, "舊路徑沒有登記，也沒有對話，不需要處理")
        self.id = (olds + news)[0]
        self.dups = (olds + news)[1:] + orphans  # 要併進 self.id 的專案

    def path(self, p):
        return self.new + p[len(self.old):] if p == self.old or p.startswith(self.old + "/") else p

    def wid(self, w):
        """工作區 ID：<專案 ID>::<路徑>，前面可能有 local| 或 worktree:"""
        for rid in [self.id, *self.dups]:
            i = w.find(rid + "::")
            if i >= 0:
                return w[:i] + self.id + "::" + self.path(w[i + len(rid) + 2:])
        return self.id if w in self.dups else w

    def deep(self, v):
        if isinstance(v, dict):
            # 終端機 ID 是背景程式認的名字，不能改
            return {self.wid(k): x if k in ("ptyId", "ptyIdsByLeafId") else self.deep(x) for k, x in v.items()}
        if isinstance(v, list):
            return [self.deep(x) for x in v]
        return self.wid(v) if isinstance(v, str) else v


def move_profile(db, old, new, workspaces):
    docs = dict(db.execute("select domain,payload from profile_state_documents"))
    repos = json.loads(docs["repos"])
    m = Move(old, new, repos, workspaces)
    rev = int(db.execute("select value from profile_state_meta where key='revision'").fetchone()[0]) + 1
    now = int(time.time() * 1000)

    def save(domain, value):
        s = dump(value)
        db.execute("update profile_state_documents set payload=?,content_hash=?,revision=?,updated_at=? where domain=?",
                   (s, sha(s), rev, now, domain))

    kept = [r for r in repos if r["id"] not in m.dups]
    for r in kept:
        if r["id"] == m.id:
            r["path"] = new
            for k in ("importedExternalWorktreePaths", "externalWorktreeInboxBaselinePaths"):
                if k in r:
                    r[k] = [p for p in map(m.path, r[k]) if p != new]
    save("repos", kept)
    setups = [s for s in json.loads(docs["projectHostSetups"]) if s.get("repoId") not in m.dups]
    gone = {s["projectId"] for s in json.loads(docs["projectHostSetups"]) if s.get("repoId") in m.dups}
    for s in setups:
        if s.get("repoId") == m.id:
            s["path"] = new
    save("projectHostSetups", setups)
    projects = json.loads(docs["projects"])
    for p in projects:
        p["sourceRepoIds"] = [i for i in p.get("sourceRepoIds", []) if i not in m.dups]
    save("projects", [p for p in projects if p["id"] not in gone or p["sourceRepoIds"]])

    for domain, want in db.execute("select domain,content_hash from profile_state_document_parts_meta").fetchall():
        q = "select part_key,payload,ordinal from profile_state_document_parts where domain=? order by ordinal"
        rows = db.execute(q, (domain,)).fetchall()
        check(sha(assemble([r[:2] for r in rows])) == want, f"{domain} 的雜湊算法和這版 Orca 不同")
        groups = {}
        for key, payload, ordinal in rows:
            groups.setdefault(dump([m.wid(k) for k in json.loads(key)]), []).append((key, payload, ordinal))
        for key, src in groups.items():
            # 舊專案的資料排最前面，當作合併的基準
            src.sort(key=lambda r: (old not in r[0], m.id not in r[0], r[2]))
            top = json.loads(key)[0]
            vals = [json.loads(p) for _, p, _ in src]
            if len(src) == 1 and src[0][0] == key and not any(i in src[0][1] for i in [m.id, *m.dups]):
                continue
            out = m.deep(vals[0])
            if len(vals) > 1:
                rest = [m.deep(v) for v in vals[1:]]
                if domain == "worktreeMeta":
                    out["priorWorktreeIds"] = list(dict.fromkeys(
                        out.get("priorWorktreeIds", []) + [json.loads(k)[0] for k, _, _ in src if k != key]))
                    out["lastActivityAt"] = max(v.get("lastActivityAt", 0) for v in [out, *rest])
                elif top == "lastVisitedAtByWorktreeId":
                    out = max([out, *rest])
                elif top == "tabGroups":
                    main = out[0]
                    for g in (g for v in rest for g in v):
                        for f in ("tabOrder", "recentTabIds"):
                            main[f] = list(dict.fromkeys(main.get(f, []) + g.get(f, [])))
                    m.group = main["id"]
                elif top in LISTS:
                    seen = {x.get("id") for x in out}
                    out += [x for v in rest for x in v if x.get("id") not in seen]
            elif domain == "worktreeMeta" and src[0][0] != key:
                out["priorWorktreeIds"] = out.get("priorWorktreeIds", []) + [json.loads(src[0][0])[0]]
            if domain == "worktreeMeta" and out.get("projectHostSetupId") in [m.id, *m.dups]:
                out["projectId"] = next(s["projectId"] for s in setups if s.get("repoId") == m.id)
            for k, _, _ in src:
                db.execute("delete from profile_state_document_parts where domain=? and part_key=?", (domain, k))
            s = dump(out)
            db.execute("insert into profile_state_document_parts(domain,part_key,ordinal,payload,content_hash) values(?,?,?,?,?)",
                       (domain, key, src[0][2], s, sha(s)))
        if domain == "workspaceSession" and hasattr(m, "group"):
            k = dump(["unifiedTabs", f"{m.id}::{new}"])
            row = db.execute("select payload from profile_state_document_parts where domain=? and part_key=?", (domain, k)).fetchone()
            g = json.loads(db.execute("select payload from profile_state_document_parts where domain=? and part_key=?",
                                      (domain, dump(["tabGroups", f"{m.id}::{new}"]))).fetchone()[0])
            ids = {x["id"] for x in g}
            tabs = [t if t.get("groupId") in ids else {**t, "groupId": m.group} for t in json.loads(row[0])]
            s = dump(tabs)
            db.execute("update profile_state_document_parts set payload=?,content_hash=? where domain=? and part_key=?", (s, sha(s), domain, k))
        rows = db.execute(q, (domain,)).fetchall()
        db.execute("update profile_state_document_parts_meta set content_hash=?,revision=?,updated_at=? where domain=?",
                   (sha(assemble([r[:2] for r in rows])), rev, now, domain))
    db.execute("update profile_state_meta set value=? where key='revision'", (str(rev),))
    return m


def move_chats(db, m):
    n = 0
    for sid, raw in db.execute("select session_id,record_json from agent_session_records").fetchall():
        r = json.loads(raw)
        r["location"]["workspaceId"] = m.wid(r["location"]["workspaceId"])
        if r.get("launchDirectory"):
            r["launchDirectory"] = m.path(r["launchDirectory"])
        if (r.get("acquiredAccount") or {}).get("scope"):
            r["acquiredAccount"]["scope"] = m.wid(r["acquiredAccount"]["scope"])
        if r != json.loads(raw):
            db.execute("update agent_session_records set record_json=? where session_id=?", (dump(r), sid))
            n += 1
    for (w,) in db.execute("select distinct workspace_id from journal_chat_state").fetchall():
        db.execute("update journal_chat_state set workspace_id=? where workspace_id=?", (m.wid(w), w))
    for col in ("cwd", "git_common_dir"):
        for (p,) in db.execute(f"select distinct {col} from journal_rewind_checkpoints where {col} is not null").fetchall():
            if m.path(p) != p:
                db.execute(f"update journal_rewind_checkpoints set {col}=? where {col}=?", (m.path(p), p))
    return n


def move(profile, chats, old, new):
    """兩個資料庫都改好、檢查過才一起存。"""
    p, c = sqlite3.connect(profile, isolation_level=None), sqlite3.connect(chats, isolation_level=None)
    workspaces = [w for (w,) in c.execute("select workspace_id from journal_chat_state")]
    total = len(workspaces)
    p.execute("begin immediate"); c.execute("begin immediate")
    m = move_profile(p, old, new, workspaces)
    n = move_chats(c, m)
    repos = json.loads(p.execute("select payload from profile_state_documents where domain='repos'").fetchone()[0])
    check([r["id"] for r in repos if r["path"] in (old, new)] == [m.id], "專案沒有合併成一筆")
    left = [w for (w,) in c.execute("select workspace_id from journal_chat_state") if m.wid(w) != w]
    check(not left, "還有對話留在舊路徑")
    check(c.execute("select count(*) from journal_chat_state").fetchone()[0] == total, "對話數量變了")
    here = c.execute("select count(*) from journal_chat_state where workspace_id=?", (f"{m.id}::{new}",)).fetchone()[0]
    for db in (p, c):
        check(db.execute("pragma quick_check").fetchone()[0] == "ok", "資料庫檢查沒過")
    c.execute("commit"); p.execute("commit")
    p.close(); c.close()
    print(f"改了 {n} 個對話；新位置共有 {here} 個。併入的其他專案 ID：{len(m.dups)} 個")


def snapshot(src, dst):
    a, b = sqlite3.connect(f"file:{src}?mode=rw", uri=True), sqlite3.connect(dst)
    a.backup(b); a.close(); b.close()


def copy_claude_settings(old, new):
    for f in [Path.home() / ".claude.json", *ORCA.glob("claude-profiles/*/home/.claude.json")]:
        if not f.is_file():
            continue
        data = json.loads(f.read_text())
        projects = data.get("projects", {})
        if old in projects and new not in projects:
            projects[new] = projects[old]
            tmp = f.with_name(f.name + ".move-tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
            shutil.copymode(f, tmp)
            os.replace(tmp, f)


def in_use():
    return subprocess.run(["lsof", "-t", str(PROFILE), str(CHATS)], capture_output=True, text=True).stdout.split()


def main():
    old, new = (a.rstrip("/") for a in sys.argv[1:3])
    check(os.path.isabs(old) and os.path.isabs(new) and old != new, "要給兩個不同的絕對路徑")
    check(Path(new).is_dir() and not Path(new).is_symlink(), "新路徑不是真的資料夾")
    check(not os.path.exists(old) or os.path.realpath(old) == os.path.realpath(new), "舊路徑還有另一份檔案")
    if "--apply" not in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            snapshot(PROFILE, f"{t}/p.db"); snapshot(CHATS, f"{t}/c.db")
            move(f"{t}/p.db", f"{t}/c.db", old, new)
        print("試跑成功，Orca 沒有被更動。")
        return
    check(not os.environ.get("ORCA_AGENT_SESSION_ID") and not os.environ.get("ORCA_TERMINAL_HANDLE"), "請在 Orca 以外的終端機執行")
    input("會關閉 Orca，進行中的對話會中斷。按 Enter 開始，Ctrl-C 取消：")
    subprocess.run(["osascript", "-e", 'quit app "Orca"'])
    for _ in range(60):
        if not in_use():
            break
        time.sleep(1)
    check(not in_use(), "Orca 還沒完全關閉")
    backup = Path.home() / f"orca-backup-{time.strftime('%Y%m%d-%H%M%S')}"
    backup.mkdir(mode=0o700)
    snapshot(PROFILE, backup / PROFILE.name); snapshot(CHATS, backup / CHATS.name)
    print("備份在", backup)
    move(PROFILE, CHATS, old, new)
    subprocess.run([sys.executable, str(Path(__file__).with_name("copy-claude-sessions.py")), old, new], check=True, stdout=subprocess.DEVNULL)
    copy_claude_settings(old, new)
    if os.path.islink(old):
        os.unlink(old)
    subprocess.run(["open", "-a", "Orca"])
    print("完成，Orca 正在重開。")


main()
