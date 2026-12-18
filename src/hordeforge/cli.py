import argparse
import os
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(prog="hf")
    root = Path(os.getenv("LOCALAPPDATA", Path.home())) / "HordeForge/phase1"
    commands = parser.add_subparsers(required=True, dest="command")
    prep = commands.add_parser("prepare")
    prep.add_argument("--repo", type=Path, default=root / "official")
    prep.add_argument("--mode", choices=["mock", "preflight"], default="mock")
    commands.add_parser("replay-p04")
    commands.add_parser("open-check")
    commands.add_parser("verify-check").add_argument("run")
    commands.add_parser("open-release")
    commands.add_parser("test-release").add_argument("run")
    obs = commands.add_parser("observe")
    obs.add_argument("--run-id", help="Omit to show the agent walkthrough")
    obs.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command in ("open-release","test-release"):
        from .release import prepare, execute
        print(prepare(root.parent) if args.command=="open-release" else execute(root.parent,args.run))
    elif args.command in ("open-check", "verify-check"):
        from .verification import create, execute
        print(create(root.parent) if args.command == "open-check" else execute(root.parent, args.run))
    elif args.command == "replay-p04":
        from .replay import import_replay
        print(import_replay(root.parent))
    elif args.command == "prepare":
        from .kernel import prepare
        try:
            print(prepare(root, args.repo, Path("mandates"), args.mode))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    else:
        import uvicorn
        from .observer.app import create_app
        uvicorn.run(create_app(root / "projection", args.run_id, archive_root=root.parent / "phase7"), host="127.0.0.1", port=args.port)

