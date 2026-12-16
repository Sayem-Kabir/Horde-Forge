"""Fixed Toy Stage 1 offline gate. Never accepts arbitrary recipes or evaluated jobs."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import time
import zipfile

from .controller import Controller, Review
from .integration import Journal, tree_digest
from .kernel import sha, verify
from .runner import IMAGE
from .observer.schemas import Release
from .stage import Task

BASE = "sha256:bc21b0346f531d55bcf3759f1f03df668fa0f0ba6bb1f5fa50f395f9dd680ea7"
LIMITS = ["--pull=never","--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
          "--user=65534:65534","--cpus=2","--memory=3g","--memory-swap=3g","--pids-limit=128"]
PROBE = """
import json,os,urllib.request as u
def request(path,data=None):
    with u.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8080')+path,data=data,timeout=5) as r:
        return r.status,r.read()
assert request('/health')[0]==200
assert json.loads(request('/counter')[1])=={'value':0}
assert request('/_test/reset',b'{"value":1000000}')==(204,b'')
assert json.loads(request('/counter/increment',b'{}')[1])=={'value':1000001}
print('PASS')
"""


def docker(*args, timeout=90):
    return subprocess.run(["docker",*args],capture_output=True,timeout=timeout,check=True).stdout.decode().strip()


def mount(src,dst):
    return ["--mount",f"type=bind,src={src},dst={dst},readonly"]


def dump(path,record):
    raw = json.dumps(record,sort_keys=True).encode()
    with path.open("xb") as f:
        f.write(raw)
    return sha(raw)


def suite_dir(root, folder):
    official = root/"phase1/official"
    hashes = verify(official)
    for name in ("harness/__init__.py","harness/http.py","harness/plugin.py",
                 "challenges/toy/test/conftest.py","challenges/toy/test/stage_1/test_counter.py"):
        data = (official/name).read_bytes()
        if sha(data)!=hashes[name]:
            raise ValueError("Test source mismatch")
        out = folder/name
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(data)
    return hashes["challenges/toy/spec/stage-1.md"]


def build(root, context, archive, tag):
    worker = "hf-build-"+secrets.token_hex(8)
    script = Path("tools/offline_builder.py").resolve()
    try:
        with archive.open("xb") as out:
            subprocess.run(["docker","run","--rm","--name",worker,"--network=none",
                *LIMITS,"--log-driver=none",*mount(root/"phase4/base.tar","/base.tar"),
                *mount(context,"/src"),*mount(script,"/build.py"),BASE,
                "python","-IB","/build.py",tag],stdout=out,timeout=90,check=True)
        docker("load","-i",str(archive))
        return docker("image","inspect",tag,"--format","{{.Id}}")
    except Exception:
        subprocess.run(["docker","rm","-f",worker],capture_output=True,timeout=15)
        raise


def exercise(root, suite, image, port, log):
    name = "hf-counter-"+secrets.token_hex(7)
    args = ["-e",f"PORT={port}"] if port!=8080 else []
    start = time.monotonic()
    cid = docker("run","-d","--name",name,"--network=none",*LIMITS,*args,image)
    try:
        while True:
            if time.monotonic()-start>=60 or docker("inspect","--format","{{.State.Running}}",cid)!="true":
                raise RuntimeError("Service unavailable")
            try:
                if docker("exec",cid,"python","-IB","-c",PROBE,timeout=10)=="PASS":
                    break
            except subprocess.CalledProcessError:
                time.sleep(.25)
        ready = round(time.monotonic()-start,3)
        if ready>60:
            raise TimeoutError("Startup deadline")
        helper = "hf-suite-"+secrets.token_hex(7)
        try:
            output = docker("run","--rm","--name",helper,"--network=container:"+cid,*LIMITS,
                "--tmpfs","/tmp:rw,noexec,nosuid,size=32m","-e","PYTHONPATH=/deps:/suite",
                "-w","/suite",*mount(suite,"/suite"),*mount(root/"phase4/suite-deps","/deps"),
                IMAGE,"python","-B","-m","pytest","-p","no:cacheprovider","-p","harness.plugin",
                "--base-url",f"http://127.0.0.1:{port}","--implementation-stage","1",
                "-q","challenges/toy/test/stage_1",timeout=75)
        except Exception:
            subprocess.run(["docker","rm","-f",helper],timeout=15,capture_output=True)
            raise
        if not re.search(r"\b8 passed\b",output):
            raise RuntimeError("Incomplete suite")
        log.append(dict(port=port,ready_seconds=ready,boundary=1000001,passed=8,
            summary=output[-240:],exit_code=0,timeout=75,network="none",
            memory=docker("stats","--no-stream","--format","{{.MemUsage}}",cid),
            log_hash=sha(subprocess.check_output(["docker","logs","--tail","30",cid],stderr=subprocess.STDOUT,timeout=10))))
    finally:
        try:
            recorded = subprocess.check_output(["docker","logs","--tail","30",cid],
                                               stderr=subprocess.STDOUT,timeout=10)
            safe = re.findall(rb'"(GET|POST) /([a-z_/]+) HTTP/1.[01]" ([0-9]{3})',recorded)
            with (suite.parent/"requests.log").open("a",encoding="ascii") as output:
                for method,path,code in safe:
                    if path in (b"health",b"counter",b"counter/increment",b"_test/reset"):
                        output.write(b" ".join((method,path,code)).decode()+"\n")
        finally:
            docker("rm","-f",cid)


def gate(root,folder,files,suite,final):
    tag = "hf-toy-"+secrets.token_hex(8)+":practice"
    log = []
    with tempfile.TemporaryDirectory() as tmp:
        context = Path(tmp)/"source"
        context.mkdir()
        for name,data in files.items():
            (context/name).write_bytes(data)
        try:
            image = build(root,context,Path(tmp)/"image.tar",tag)
            for port in ((8123,8080) if final else (8123,)):
                exercise(root,suite,image,port,log)
            return dict(image=image,base=BASE,source=tree_digest(files),checks=log,
                        builder=sha(Path("tools/offline_builder.py").read_bytes()),
                        cache=False,network="none")
        finally:
            subprocess.run(["docker","image","rm",tag],capture_output=True,timeout=30)

def publish(root,view):
    public = root/"phase1/projection"
    public.mkdir(parents=True,exist_ok=True)
    view.utc = datetime.now(timezone.utc)
    tmp = public/(view.run+".tmp")
    tmp.write_bytes(view.model_dump_json().encode())
    tmp.replace(public/(view.run+".json"))


def prepare(root):
    run = "release-"+secrets.token_hex(8)
    folder = root/"phase4"/run
    folder.mkdir(parents=True)
    publish(root,Release(run=run,seq=1,state="Prepared",utc=datetime.now(timezone.utc)))
    return run


def check_package(path,files):
    with zipfile.ZipFile(path) as archive:
        if sorted(archive.namelist())!=sorted(files) or any(
                archive.read(name)!=data for name,data in files.items()):
            raise ValueError("Package drift")
    return sha(path.read_bytes())


def execute(root,run):
    if not re.fullmatch(r"release-[a-f0-9]{16}",run):
        raise ValueError("Invalid run")
    folder = root/"phase4"/run
    (folder/"started").touch(exist_ok=False)
    view = Release(run=run,seq=1,state="Prepared",utc=datetime.now(timezone.utc))

    def status(state):
        view.seq+=1
        view.state=state
        publish(root,view)

    try:
        status("Testing integration")
        suite = folder/"suite"
        spec = suite_dir(root,suite)
        service = Path("examples/toy-stage1")
        files = {name:(service/name).read_bytes() for name in ("app.py","Dockerfile","RUN.md")}
        candidate = tree_digest(files)
        deps = root/"phase4/suite-deps"
        dependencies = tree_digest({p.relative_to(deps).as_posix():p.read_bytes()
                                    for p in deps.rglob("*") if p.is_file()})
        scope = sha((spec+dependencies+BASE+IMAGE+sha(Path("tools/offline_builder.py").read_bytes())).encode())
        controller = Controller(folder/"controller.sqlite",3,1)
        controller.activate(scope,[Task("baseline",("api",)),Task("repair",("regression",),("baseline",))],
                            ("api","regression"))
        controller.prepare_chain(Review("candidate","baseline",scope,candidate),
                                 Review("reserve","repair",scope,"unassigned",candidate))
        journal = Journal(folder/"integration",controller,service=True)
        parent = journal.initialize({k:b"" for k in files})
        controller.mark_sent("candidate")
        controller.receive("candidate","local-check","discriminator_a")
        epoch = controller.claim("candidate",ttl=120)
        staged = {}

        def test(tree):
            staged.update(gate(root,folder,tree,suite,False))
            dump(folder/"staged.json",staged)
            if not controller.finish(epoch,"VERIFIED"):
                raise ValueError("Verification lease expired")
            return "VERIFIED"

        target = journal.integrate(parent,files,scope,epoch,test)
        summary = journal.outcome(scope,epoch,0,"toy counter")
        if summary["status"]!="INTEGRATED" or journal.recover(scope,epoch)!=target:
            raise ValueError("Integration incomplete")
        view.recovery="Reconciled"
        view.revision=target
        view.tree=summary["tree"]
        view.evidence=summary["evidence"]
        status("Rebuilding")
        controller.release_hold(scope,epoch)
        tree,clean = journal.snapshot(target)
        if tree!=view.tree or clean!=files:
            raise ValueError("Source drift")
        final = gate(root,folder,clean,suite,True)
        if final["image"]!=staged["image"] or final["source"]!=candidate:
            raise ValueError("Rebuild drift")
        view.checks = [x["passed"] for x in final["checks"]]
        status("Checking package")
        package = folder/"toy-stage1.zip"
        with zipfile.ZipFile(package,"x") as archive:
            for name in sorted(clean):
                archive.writestr(zipfile.ZipInfo(name),clean[name])
        if journal.recover(scope,epoch)!=target or journal.snapshot(target)!=(tree,clean) or controller.verdict("candidate")!="VERIFIED":
            raise ValueError("Accepted tree changed")
        view.package=check_package(package,clean)
        controller.settle("release",1)
        view.report=dump(folder/"release.json",dict(run=run,track="toy",stage=1,
            revision=target,tree=tree,evidence=view.evidence,package=view.package,scope=scope,
            dependencies=dependencies,suite_image=IMAGE,integrated=staged,final=final,
            request_log=sha((folder/"requests.log").read_bytes()),
            budget=controller.snapshot(),recovery=view.recovery))
        status("Ready")
        return view.report
    except Exception as exc:
        dump(folder/"failure.json",dict(step=view.state,error=type(exc).__name__,
             exit_code=getattr(exc,"returncode",None),timeout=getattr(exc,"timeout",None)))
        view.recovery="Blocked"
        status("Blocked")
        raise
