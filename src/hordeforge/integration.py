"""Kernel-owned practice repository. No seat checkout or service publication."""
from contextlib import closing, contextmanager
import json
import os
import re
import sqlite3
import subprocess

from .kernel import sha
from .replay import FILES

REF = "refs/hordeforge/accepted"
ZERO = "0"*40


def tree_digest(files):
    return sha(json.dumps({k:sha(v) for k,v in files.items()},sort_keys=True).encode())


def oid(value):
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Invalid object ID")
    return value


class Journal:
    def __init__(self, folder, controller=None, service=False):
        self.files = ("app.py","Dockerfile","RUN.md") if service else FILES
        self.controller = controller
        self.folder = folder
        self.repo = folder/"practice.git"

    def git(self, *args, data=b""):
        env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        return subprocess.run(["git","-c","user.name=HordeForge","-c","user.email=kernel@localhost",
            "-c","core.hooksPath="+os.devnull,*args], cwd=self.repo, env=env,
            input=data, capture_output=True, check=True, timeout=15).stdout

    def commit(self, files, parent=None):
        if set(files)!=set(self.files) or any(len(blob)>8192 for blob in files.values()):
            raise ValueError("Unexpected practice tree")
        lines = []
        for name in sorted(files):
            obj = self.git("hash-object","-w","--stdin",data=files[name]).strip()
            lines.append(b"100644 blob "+obj+b"\t"+name.encode()+b"\n")
        tree = self.git("mktree",data=b"".join(lines)).decode().strip()
        parents = ["-p",oid(parent)] if parent else []
        return oid(self.git("commit-tree",tree,*parents,"-m","Practice checkpoint").decode().strip())

    @contextmanager
    def locked(self):
        # The independent lock database never contains journal state.
        with closing(sqlite3.connect(self.folder/"lock.sqlite",timeout=120)) as lock:
            lock.execute("BEGIN EXCLUSIVE")
            with closing(sqlite3.connect(self.folder/"journal.sqlite")) as db:
                db.row_factory = sqlite3.Row
                yield db

    def initialize(self, files):
        self.folder.mkdir(parents=True,exist_ok=False)
        self.repo.mkdir()
        self.git("init","--bare","--object-format=sha1",".")
        base = self.commit(files)
        self.git("update-ref",REF,base,ZERO)
        with self.locked() as db, db:
            db.execute("CREATE TABLE accepted(id INTEGER PRIMARY KEY, revision TEXT)")
            db.execute("INSERT INTO accepted VALUES(1,?)",(base,))
            db.execute("""CREATE TABLE ops(id INTEGER PRIMARY KEY, parent TEXT, target TEXT,
                scope TEXT, epoch INTEGER, digest TEXT, state TEXT, reason TEXT)""")
        return base

    def actual(self):
        try:
            return oid(self.git("rev-parse","--verify",REF+"^{commit}").decode().strip())
        except subprocess.CalledProcessError:
            return None

    def snapshot(self, target):
        tree = self.git("rev-parse",oid(target)+"^{tree}").decode().strip()
        files = {f:self.git("show",target+":"+f) for f in self.files}
        return oid(tree), files

    def authorized(self, scope, epoch, target, verified=False):
        if self.controller is None:
            return True
        files = self.snapshot(target)[1]
        return self.controller.authorized(scope,epoch,tree_digest(files),verified)

    def _valid(self, row):
        try:
            raw = (self.folder/(row["digest"]+".json")).read_bytes()
            evidence = json.loads(raw)
            tree, _ = self.snapshot(row["target"])
            return (sha(raw)==row["digest"] and evidence["tree"]==tree and
                    evidence["target"]==row["target"] and evidence["parent"]==row["parent"]
                    and evidence["scope"]==row["scope"] and evidence["epoch"]==row["epoch"]
                    and evidence["result"]=="VERIFIED")
        except (OSError,ValueError,KeyError,subprocess.CalledProcessError):
            return False

    def _resolve(self, db, scope, epoch, checkpoint):
        current = db.execute("SELECT revision FROM accepted WHERE id=1").fetchone()[0]
        if db.execute("SELECT 1 FROM ops WHERE state='CONFLICT'").fetchone():
            raise ValueError("Integration frozen")
        row = db.execute("SELECT * FROM ops WHERE state='INTENT'").fetchone()
        actual = self.actual()
        if not row:
            last = db.execute("SELECT * FROM ops WHERE state='APPLIED' ORDER BY id DESC LIMIT 1").fetchone()
            if actual != current or (last and (last["target"]!=current or not self._valid(last))):
                with db:
                    db.execute("INSERT INTO ops(parent,target,state,reason) VALUES(?,?,'CONFLICT','drift')",
                               (current,actual))
                raise ValueError("Accepted state drift")
            return current
        state = "CONFLICT"
        if current==row["parent"] and self._valid(row):
            if actual==current:
                checkpoint("before")
                if ((scope,epoch)!=(row["scope"],row["epoch"]) or
                        not self.authorized(scope,epoch,row["target"],verified=True)):
                    state = "ABANDONED"
                else:
                    self.git("update-ref",REF,oid(row["target"]),oid(current))
                    checkpoint("after")
                    actual = self.actual()
            if actual==row["target"] and self._valid(row):
                state = "APPLIED"
        with db:
            db.execute("UPDATE ops SET state=? WHERE id=?",(state,row["id"]))
            if state=="APPLIED":
                db.execute("UPDATE accepted SET revision=? WHERE id=1",(actual,))
        if state=="CONFLICT":
            raise ValueError("Unverifiable integration")
        return actual

    def recover(self, scope, epoch):
        with self.locked() as db:
            return self._resolve(db, scope, epoch, lambda _:None)

    def integrate(self, parent, files, scope, epoch, check, checkpoint=lambda _:None):
        with self.locked() as db:
            current = self._resolve(db, scope, epoch, lambda _:None)
            target = self.commit(files,oid(parent))
            self.git("update-ref","refs/hordeforge/checkpoints/"+target,target)
            tree, staged = self.snapshot(target)
            result = "STALE" if parent!=current or not self.authorized(scope,epoch,target) else check(staged)
            if result not in ("STALE","FAILED","VERIFIED","UNCERTAIN","INFRASTRUCTURE","INVALID_TEST"):
                raise ValueError("Invalid verdict")
            raw = json.dumps(dict(parent=parent,target=target,tree=tree,scope=scope,
                                  epoch=epoch,result=result),sort_keys=True).encode()
            digest = sha(raw)
            path = self.folder/(digest+".json")
            if not path.exists():
                with path.open("xb") as out:
                    out.write(raw)
                    out.flush()
                    os.fsync(out.fileno())
            if path.read_bytes()!=raw:
                raise ValueError("Evidence conflict")
            state = "INTENT" if result=="VERIFIED" else "REJECTED"
            with db:
                db.execute("INSERT INTO ops(parent,target,scope,epoch,digest,state,reason) VALUES(?,?,?,?,?,?,?)",
                           (parent,target,scope,epoch,digest,state,result))
            if state=="REJECTED":
                return current
            return self._resolve(db, scope, epoch, checkpoint)

    def outcome(self, scope, epoch, repairs_left, requirement):
        with self.locked() as db:
            accepted = self._resolve(db, scope, epoch, lambda _:None)
            row = db.execute("""SELECT state,reason,digest,target FROM ops
                WHERE scope=? AND epoch=? ORDER BY id DESC LIMIT 1""",(scope,epoch)).fetchone()
            if self.controller is not None:
                repairs_left = self.controller.remaining_repairs(scope)
            status = "INCOMPLETE"
            if row and row["state"]=="APPLIED" and row["target"]==accepted:
                status = "INTEGRATED"
            elif row and row["reason"]=="FAILED" and repairs_left>0:
                status = "REPAIR_REQUIRED"
            return dict(status=status,accepted=accepted,tree=self.snapshot(accepted)[0],
                        evidence=row["digest"] if row else None,
                        next_requirement=None if status=="INTEGRATED" else requirement)
