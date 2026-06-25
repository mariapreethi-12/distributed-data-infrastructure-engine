FROM gcc:14 AS build
RUN apt-get update && apt-get install -y --no-install-recommends cmake && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY . .
RUN cmake -S . -B build && cmake --build build --config Release

FROM debian:bookworm-slim
COPY --from=build /src/build/indexer /usr/local/bin/indexer
ENTRYPOINT ["/usr/local/bin/indexer"]

