# Exposure Stage 1

From `stage-1/` run:

```sh
docker build -t exposure . && docker run -d --name exposure -e PORT=8080 -p 8080:8080 exposure
```

Check `curl localhost:8080/health`, then POST the initial configuration to `/_test/reset`. Restart with `docker restart exposure`; the synced journal lives in `/data` in the container. Run one process per data directory. Keep test endpoints private: exports contain credentials and request history. Export is a checksummed sequence of encoded requests, not a signature. Import verifies integrity and replays the sequence into isolated state before replacement.

Development: `go test ./...` and `go run .` (default port 8080; journal in current directory).
