# Local Toy Stage 1 fixture

From this directory with the pinned Python base present, run

    docker build --network=none --no-cache -t hf-toy-local . && docker run --rm -p 127.0.0.1:8080:8080 hf-toy-local

The service reads PORT and defaults to 8080. No data survives a restart.
This factory fixture is for practice only.
