FROM golang:1.26 AS build
WORKDIR /src
COPY go.mod *.go ./
RUN CGO_ENABLED=0 go build -o /exposure .
FROM scratch
COPY --from=build /exposure /exposure
WORKDIR /data
ENTRYPOINT ["/exposure"]
