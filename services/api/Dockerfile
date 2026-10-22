FROM ubuntu:24.04 AS builder
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake libboost-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY . .
RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel
FROM ubuntu:24.04
RUN useradd --system --uid 10001 app
COPY --from=builder /src/build/azurescale-api /usr/local/bin/azurescale-api
USER app
EXPOSE 8080
CMD ["azurescale-api"]
