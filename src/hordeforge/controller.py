"""Single-worker practice controller. Only the seat may transmit a BAND message."""
from dataclasses import dataclass
import time

from .stage import Budget, plan


@dataclass(frozen=True)
class Review:
    ref: str
    task: str
    scope: str
    candidate: str
    parent: str | None = None


class Controller(Budget):
    def __init__(self, path, cap, hold, clock=time.time):
        super().__init__(path, cap, hold)
        self.clock = clock
        with self.write() as db:
            db.execute("CREATE TABLE IF NOT EXISTS current(id INTEGER PRIMARY KEY, scope TEXT)")
            db.execute("""CREATE TABLE IF NOT EXISTS reviews(
                epoch INTEGER PRIMARY KEY, ref TEXT UNIQUE, task TEXT, scope TEXT,
                candidate TEXT, parent TEXT, state TEXT, receipt TEXT, expires REAL, verdict TEXT)""")
            db.execute("CREATE TABLE IF NOT EXISTS quarantine(epoch INTEGER, reason TEXT, at REAL)")

    def activate(self, scope, tasks, required):
        order = plan(tasks, required)
        if not scope or order != ("baseline","repair"):
            raise ValueError("Invalid repair plan")
        with self.write() as db:
            db.execute("INSERT OR REPLACE INTO current VALUES(1,?)",(scope,))
            db.execute("UPDATE reviews SET state='retired' WHERE scope!=? AND state!='retired'",(scope,))
        return order

    def prepare_chain(self, baseline, repair):
        if (baseline.task != "baseline" or baseline.parent or repair.task != "repair"
                or repair.parent != baseline.candidate or repair.scope != baseline.scope
                or baseline.candidate == repair.candidate or baseline.ref == repair.ref):
            raise ValueError("Invalid lineage")
        with self.write() as db:
            if db.execute("SELECT scope FROM current").fetchone() != (baseline.scope,):
                raise ValueError("Inactive scope")
            for r in (baseline, repair):
                row = db.execute("SELECT task,scope,candidate,parent FROM reviews WHERE ref=?",(r.ref,)).fetchone()
                if row and row != (r.task,r.scope,r.candidate,r.parent):
                    raise ValueError("Review collision")
                if row:
                    continue
                if db.execute("SELECT 1 FROM reviews WHERE scope=? AND task=? AND state!='expired'",
                              (r.scope,r.task)).fetchone():
                    raise ValueError("Attempt limit")
                if self.totals(db)["available"] < 1 or db.execute("SELECT 1 FROM debits WHERE used>units").fetchone():
                    raise ValueError("Budget exhausted")
                db.execute("INSERT INTO debits(ref,digest,units) VALUES(?,?,1)",(r.ref,r.candidate))
                db.execute("""INSERT INTO reviews(ref,task,scope,candidate,parent,state)
                              VALUES(?,?,?,?,?,'reserved')""",(r.ref,r.task,r.scope,r.candidate,r.parent))

    def mark_sent(self, ref):
        # Record intent before a possible send. Uncertain delivery must be reconciled.
        with self.write() as db:
            rec = db.execute("SELECT task,scope,parent FROM reviews WHERE ref=? AND state='reserved'",(ref,)).fetchone()
            if not rec:
                return False
            task,scope,parent = rec
            if task == "repair" and not db.execute("""SELECT 1 FROM reviews WHERE scope=? AND candidate=?
                    AND task='baseline' AND state='done' AND verdict='FAILED'""",(scope,parent)).fetchone():
                raise ValueError("Confirmed defect required")
            db.execute("UPDATE reviews SET state='pending' WHERE ref=?",(ref,))
            return True

    def receive(self, ref, receipt, actor):
        if actor != "discriminator_a" or not receipt:
            raise PermissionError("Wrong recipient")
        with self.write() as db:
            row = db.execute("SELECT state,receipt FROM reviews WHERE ref=?",(ref,)).fetchone()
            if not row or row[0] != "pending":
                if row and row[1] == receipt:
                    return False
                raise ValueError("Unexpected receipt")
            db.execute("UPDATE reviews SET state='received',receipt=? WHERE ref=?",(receipt,ref))
            return True

    def claim(self, ref, ttl=110):
        if not 0 < ttl <= 120:
            raise ValueError("Invalid lease")
        with self.write() as db:
            now = self.clock()
            db.execute("UPDATE reviews SET state='expired' WHERE state='active' AND expires<=?",(now,))
            if db.execute("SELECT 1 FROM reviews WHERE state='active'").fetchone():
                raise ValueError("Worker busy")
            row = db.execute("SELECT epoch FROM reviews WHERE ref=? AND state='received'",(ref,)).fetchone()
            if not row:
                raise ValueError("Not claimable")
            db.execute("UPDATE reviews SET state='active',expires=? WHERE ref=?",(now+ttl,ref))
            db.execute("UPDATE debits SET state='started' WHERE ref=?",(ref,))
            return row[0]

    def reassign(self, ref, fresh):
        """Explicit replacement only. Preserve the previous debit as unknown."""
        with self.write() as db:
            prior = db.execute("""SELECT task,scope,candidate,parent FROM reviews WHERE ref=?
                AND state IN ('active','expired') AND expires<=?
                AND scope=(SELECT scope FROM current)""",(ref,self.clock())).fetchone()
            if not prior or self.totals(db)["available"] < 1:
                raise ValueError("Cannot reassign")
            if db.execute("SELECT 1 FROM reviews WHERE scope=? AND task=? AND ref!=?",
                          (prior[1],prior[0],ref)).fetchone():
                raise ValueError("Replacement limit")
            db.execute("UPDATE reviews SET state='expired' WHERE ref=?",(ref,))
            db.execute("INSERT INTO debits(ref,digest,units) VALUES(?,?,1)",(fresh,prior[2]))
            db.execute("""INSERT INTO reviews(ref,task,scope,candidate,parent,state)
                          VALUES(?,?,?,?,?,'reserved')""",(fresh,*prior))

    def finish(self, epoch, verdict):
        if verdict not in {"VERIFIED","FAILED","INVALID_TEST","UNCERTAIN","INFRASTRUCTURE"}:
            raise ValueError("Invalid verdict")
        with self.write() as db:
            now = self.clock()
            active = db.execute("""SELECT ref FROM reviews WHERE epoch=? AND state='active'
                                AND scope=(SELECT scope FROM current) AND expires>?""",(epoch,now)).fetchone()
            if not active:
                db.execute("INSERT INTO quarantine VALUES(?,?,?)",(epoch,"stale",now))
                return False
            db.execute("UPDATE reviews SET state='done',verdict=? WHERE epoch=?",(verdict,epoch))
            if verdict != "INFRASTRUCTURE":
                db.execute("UPDATE debits SET state='done',used=1 WHERE ref=?",active)
            return True

    def verdict(self, ref):
        with self.write() as db:
            row = db.execute("""SELECT verdict FROM reviews WHERE ref=? AND state='done'
                              AND scope=(SELECT scope FROM current)""",(ref,)).fetchone()
            return row[0] if row else None

    def authorized(self, scope, epoch, candidate, verified=False):
        with self.write() as db:
            return bool(db.execute("""SELECT 1 FROM reviews WHERE epoch=? AND scope=?
                AND scope=(SELECT scope FROM current) AND candidate=? AND expires>?
                AND ((state='active' AND ?=0) OR (state='done' AND verdict='VERIFIED'))""",
                (epoch,scope,candidate,self.clock(),int(verified))).fetchone())

    def remaining_repairs(self, scope):
        with self.write() as db:
            return int(bool(db.execute("""SELECT 1 FROM reviews WHERE task='repair'
                AND scope=? AND scope=(SELECT scope FROM current) AND state='reserved'""",
                (scope,)).fetchone()))

    def release_hold(self, scope, epoch):
        with self.write() as db:
            if not db.execute("""SELECT 1 FROM reviews WHERE epoch=? AND scope=?
                    AND scope=(SELECT scope FROM current) AND state='done' AND verdict='VERIFIED'""",
                    (epoch,scope)).fetchone():
                raise ValueError("No current verification")
            db.execute("UPDATE debits SET used=0,state='cancelled' WHERE ref IN (SELECT ref FROM reviews WHERE scope=? AND state='reserved')",(scope,))
            db.execute("UPDATE reviews SET state='retired' WHERE scope=? AND state='reserved'",(scope,))
            if not db.execute("UPDATE limits SET hold=hold-1 WHERE id=1 AND hold>=1").rowcount:
                raise ValueError("Release hold exhausted")
            db.execute("INSERT INTO debits(ref,digest,units,state) VALUES('release',?,1,'started')",(scope,))
