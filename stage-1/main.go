package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"io"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"unicode/utf8"
)

type server struct {
	mu      sync.Mutex
	imports sync.Mutex
	fleet   *state
	history []byte
	file    *os.File
	path    string
	summary response
}

func must(err error) {
	if err != nil {
		log.Fatal(err)
	}
}
func (srv *server) replace(fleet *state, data []byte) {
	file, err := os.OpenFile(srv.path+".tmp", os.O_CREATE|os.O_TRUNC|os.O_WRONLY|os.O_APPEND, 0600)
	must(err)
	_, err = file.Write(data)
	must(err)
	must(file.Sync())
	must(os.Rename(srv.path+".tmp", srv.path))
	dir, err := os.Open(filepath.Dir(srv.path))
	must(err)
	must(dir.Sync())
	must(dir.Close())
	if srv.file != nil {
		must(srv.file.Close())
	}
	srv.file = file
	srv.fleet = fleet
	srv.history = data
	srv.summary = response{}
}
func restore(data []byte) *state {
	if len(data) == 0 {
		return &state{}
	}
	first, rest, found := bytes.Cut(data, []byte{'\n'})
	require(found)
	value := decode(first)
	fleet := reset(value)
	require(bytes.Equal(encode(value), first))
	for len(rest) > 0 {
		line, remaining, ok := bytes.Cut(rest, []byte{'\n'})
		require(ok)
		rest = remaining
		var ev event
		require(json.Unmarshal(line, &ev) == nil)
		_, record := fleet.request(true, &ev, nil, true)
		require(record && bytes.Equal(encode(ev), line))
	}
	return fleet
}
func start(path string) *server {
	srv := &server{path: path}
	data, err := os.ReadFile(path)
	if os.IsNotExist(err) {
		srv.replace(&state{}, nil)
		return srv
	}
	must(err)
	complete := bytes.LastIndexByte(data, '\n') + 1
	if complete != len(data) {
		must(os.Truncate(path, int64(complete)))
		data = data[:complete]
	}
	srv.fleet = restore(data)
	srv.history = data
	srv.file, err = os.OpenFile(path, os.O_WRONLY|os.O_APPEND, 0600)
	must(err)
	return srv
}
func checksum(data []byte) string { hash := sha256.Sum256(data); return hex.EncodeToString(hash[:]) }

type snapshot struct {
	Journal []byte `json:"journal"`
	Hash    string `json:"sha256"`
}

func (srv *server) serve(req *http.Request, data []byte) (result response) {
	defer validation(&result)
	if req.Method == "POST" && req.URL.Path == "/_test/import" {
		srv.imports.Lock()
		defer srv.imports.Unlock()
		body := fields(decode(data), "journal", "sha256")
		encoded, ok := body["journal"].(string)
		require(ok && !strings.ContainsAny(encoded, "\r\n"))
		journal, err := base64.StdEncoding.Strict().DecodeString(encoded)
		require(err == nil && text(body["sha256"]) == checksum(journal))
		fleet := restore(journal)
		srv.mu.Lock()
		defer srv.mu.Unlock()
		srv.replace(fleet, journal)
		return response{204, nil}
	}
	srv.mu.Lock()
	defer srv.mu.Unlock()
	path := req.URL.Path
	post := req.Method == "POST"
	if !post && req.Method != "GET" {
		return missing()
	}
	if !post && path == "/health" {
		require(len(data) == 0)
		return reply(200, obj{"ready": true})
	}
	if !post && path == "/_test/export" {
		require(len(data) == 0)
		return reply(200, snapshot{append([]byte{}, srv.history...), checksum(srv.history)})
	}
	if post && path == "/_test/reset" {
		value := decode(data)
		fleet := reset(value)
		srv.replace(fleet, append(encode(value), '\n'))
		return response{204, nil}
	}
	auth := req.Header.Get("Authorization")
	if !strings.HasPrefix(auth, "Bearer ") || len(req.Header.Values("Authorization")) != 1 || !utf8.ValidString(auth) {
		return failure(401, "unauthenticated")
	}
	ev := event{Token: auth[7:], Path: path, Body: data}
	if len(req.Header.Values("Idempotency-Key")) == 1 {
		ev.Key = req.Header.Get("Idempotency-Key")
	}
	if !post && path == "/summary" && len(data) == 0 && srv.summary.status == 200 && srv.fleet.current[caller{"ops", ""}] == ev.Token {
		return srv.summary
	}
	result, record := srv.fleet.request(post, &ev, req.URL.Query(), false)
	if record {
		line := append(encode(ev), '\n')
		_, err := srv.file.Write(line)
		must(err)
		must(srv.file.Sync())
		srv.history = append(srv.history, line...)
		srv.summary = response{}
	} else if !post && path == "/summary" && result.status == 200 {
		srv.summary = result
	}
	return result
}
func (srv *server) ServeHTTP(writer http.ResponseWriter, req *http.Request) {
	data, err := io.ReadAll(req.Body)
	if err != nil {
		data = []byte("!")
	}
	result := srv.serve(req, data)
	writer.Header().Set("Content-Type", "application/json")
	writer.WriteHeader(result.status)
	if len(result.body) > 0 {
		_, _ = writer.Write(result.body)
	}
}
func main() {
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	log.Fatal(http.ListenAndServe(":"+port, start("journal")))
}
