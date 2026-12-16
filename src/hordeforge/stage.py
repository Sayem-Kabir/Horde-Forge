"""Single-worker stage validation and local check admission."""
from contextlib import closing, contextmanager
from dataclasses import dataclass
from graphlib import TopologicalSorter, CycleError
import json
import sqlite3

from .kernel import sha


@dataclass(frozen=True)
class Task:
    name: str
    covers: tuple[str, ...]
    needs: tuple[str, ...] = ()
    risk: int = 0


def plan(tasks, required):
    tasks = tuple(tasks)
    graph = {t.name: set(t.needs) for t in tasks}
    if not graph or len(graph) != len(tasks) or any(not name for name in graph):
        raise ValueError("Empty or duplicate task")
    missing = set().union(*graph.values()) - graph.keys()
    if missing:
        raise ValueError(f"Unknown dependencies: {sorted(missing)}")
    sorter = TopologicalSorter(graph)
    try:
        sorter.prepare()
    except CycleError:
        raise ValueError("Dependency cycle") from None
    uncovered = set(required) - {c for task in tasks for c in task.covers}
    if uncovered:
        raise ValueError(f"Uncovered requirements: {sorted(uncovered)}")
    mandatory = {t.name for t in tasks if set(t.covers).intersection(required)}
    pending = list(mandatory)
    while pending:
        for parent in graph[pending.pop()] - mandatory:
            mandatory.add(parent)
            pending.append(parent)
    risks = {t.name:t.risk for t in tasks}
    ready, ordered = set(), []
    while sorter.is_active():
        ready.update(sorter.get_ready())
        name = min(ready, key=lambda n:(n not in mandatory, -risks[n], n))
        ready.remove(name)
        ordered.append(name)
        sorter.done(name)
    return tuple(ordered)


def fingerprint(stage, job, suite, dependencies):
    return sha(json.dumps([stage,job,suite,dependencies],sort_keys=True).encode())


class Budget:
    """One local unit is one admission to a fixed isolated check, never a token."""
    def __init__(self, path, cap, hold):
        if type(cap) is not int or type(hold) is not int or not 0 <= hold <= cap:
            raise ValueError("Invalid budget")
        self.path = path
        with self.write() as db:
            db.execute("CREATE TABLE IF NOT EXISTS limits(id INTEGER PRIMARY KEY, cap INTEGER, hold INTEGER)")
            db.execute("INSERT OR IGNORE INTO limits VALUES(1,?,?)", (cap,hold))
            db.execute("""CREATE TABLE IF NOT EXISTS debits(
                ref TEXT PRIMARY KEY, digest TEXT, units INTEGER, used INTEGER,
                state TEXT DEFAULT 'reserved')""")

            actual = db.execute("SELECT cap,hold FROM limits WHERE id=1").fetchone()
            released = db.execute("SELECT units FROM debits WHERE ref='release'").fetchone()
            if actual != (cap,hold-(released[0] if released else 0)):
                raise ValueError("Budget changed")

    @contextmanager
    def write(self):
        with closing(sqlite3.connect(self.path,timeout=5)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    @staticmethod
    def totals(db):
        cap,hold = db.execute("SELECT cap,hold FROM limits WHERE id=1").fetchone()
        spent,reserved = db.execute("""SELECT coalesce(sum(used),0),
            coalesce(sum(CASE WHEN used IS NULL THEN units ELSE 0 END),0) FROM debits""").fetchone()
        return dict(cap=cap,hold=hold,spent=spent,reserved=reserved,
                    available=cap-hold-spent-reserved)

    def reserve(self, ref, digest, units):
        if type(units) is not int or units <= 0 or not ref or not digest:
            raise ValueError("Invalid reservation")
        with self.write() as db:
            row = db.execute("SELECT digest,units FROM debits WHERE ref=?", (ref,)).fetchone()
            if row:
                if row != (digest,units):
                    raise ValueError("Reference collision")
                return False
            if (self.totals(db)["available"] < units or
                    db.execute("SELECT 1 FROM debits WHERE used>units").fetchone()):
                raise ValueError("Budget exhausted")
            db.execute("INSERT INTO debits(ref,digest,units) VALUES(?,?,?)",(ref,digest,units))
            return True

    def start(self,ref):
        with self.write() as db:
            return db.execute("UPDATE debits SET state='started' WHERE ref=? AND state='reserved'",
                              (ref,)).rowcount == 1

    def settle(self,ref,used):
        if type(used) is not int or used < 0:
            raise ValueError("Invalid usage")
        with self.write() as db:
            if not db.execute("UPDATE debits SET state='done',used=? WHERE ref=? AND state='started'",
                              (used,ref)).rowcount:
                raise ValueError("No outstanding check")

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN")
            return self.totals(db)
