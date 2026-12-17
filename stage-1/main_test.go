package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"sync"
	"testing"
	"time"
)

const config = `{"teams":[{"team_id":"t","token":"team"}],"deployments":[{"team_id":"t","deployment_id":"d","criticality":3,"windows":[0,1]}],"feed_token":"f","scanner_token":"s","ops_token":"o"}`

func call(srv *server, token, path, key string, data []byte) response {
	method := "GET"
	if data != nil {
		method = "POST"
	}
	req := httptest.NewRequest(method, path, bytes.NewReader(data))
	req.Header.Set("Authorization", "Bearer "+token)
	req.Header.Set("Idempotency-Key", key)
	rec := httptest.NewRecorder()
	srv.ServeHTTP(rec, req)
	return response{rec.Code, rec.Body.Bytes()}
}
func TestLifecycle(test *testing.T) {
	path := test.TempDir() + "/journal"
	srv := start(path)
	defer func() { srv.file.Close() }()
	check := func(status int, token, path, key, body, contains string) []byte {
		test.Helper()
		var data []byte
		if body != "" {
			data = []byte(body)
		}
		got := call(srv, token, path, key, data)
		if got.status != status || !bytes.Contains(got.body, []byte(contains)) {
			test.Fatalf("%s: %d %s", path, got.status, got.body)
		}
		return got.body
	}
	check(204, "", "/_test/reset", "", config, "")
	scan := `{"day":0,"packages":[{"package":"p","version":"1.0.0"}]}`
	route := "/deployments/d/scans"
	check(401, "x", route, "", "!", "unauthenticated")
	check(403, "o", "/deployments/none/scans", "", "!", "forbidden")
	check(404, "s", "/deployments/none/scans", "", "!", "not_found")
	check(409, "s", route, "a", scan, "unknown_release")
	for _, ver := range []string{"01.0.0", "1.0", "-1.0.0", "1.0.000", "1.0.0x", "1000000000.1.0"} {
		check(422, "f", "/releases", "bad", fmt.Sprintf(`{"day":999,"package":"p","version":%q}`, ver), "validation_failed")
	}
	for _, ver := range []string{"1.0.0", "1.10.0", "1.9.0"} {
		check(201, "f", "/releases", ver, fmt.Sprintf(`{"day":0,"package":"p","version":%q}`, ver), ver)
	}
	check(409, "s", route, "a", scan, "unknown_release")
	check(200, "s", route, "b", scan, "1.0.0")
	check(201, "f", "/advisories", "A", `{"advisory_id":"A","day":1,"package":"p","severity":90,"likelihood":0,"ranges":[{"introduced":null,"fixed":"1.10.0"}]}`, "published_day")
	check(200, "s", route, "c", `{"day":8,"packages":[{"version":"1.9.0","package":"p"}]}`, "1.9.0")
	check(200, "team", "/exposures", "", "", `"fix_by":8`)
	check(201, "o", "/plans", "plan", `{"day":8,"slots":1}`, "1.10.0")
	check(200, "f", "/advisories/A/exploited", "exp", `{"day":9}`, "exploited_day")
	check(200, "o", "/summary", "", "", `"risk":13500`)
	check(200, "o", "/tokens", "rotate", `{"role":"scanner","token":"s2","day":9}`, `"role":"scanner"`)
	check(401, "s", route, "b", scan, "unauthenticated")
	check(200, "s2", route, "b", scan, "1.0.0")
	check(409, "s2", route, "b", `{"day":1,"packages":[]}`, "idempotency_key_reuse")
	exported := check(200, "", "/_test/export", "", "", "sha256")
	var doc snapshot
	json.Unmarshal(exported, &doc)
	doc.Journal = append(doc.Journal, doc.Journal...)
	doc.Hash = checksum(doc.Journal)
	check(422, "", "/_test/import", "", string(encode(doc)), "validation_failed")
	check(422, "", "/_test/reset", "", `{}`, "validation_failed")
	check(200, "o", "/summary", "", "", `"risk":13500`)
	check(204, "", "/_test/reset", "", config, "")
	check(204, "", "/_test/import", "", string(exported), "")
	srv.file.WriteString(`{"partial"`)
	srv.file.Close()
	srv = start(path)
	check(200, "o", "/summary", "", "", `"risk":13500`)
	check(409, "s2", route, "a", scan, "unknown_release")
	check(200, "s2", route, "d", `{"day":9,"packages":[]}`, "packages")
	check(200, "o", "/summary", "", "", `"risk":0`)
	check(200, "s2", route, "reopen", `{"day":10,"packages":[{"package":"p","version":"1.0.0"}]}`, "1.0.0")
	check(200, "team", "/exposures?after=d%2F0&limit=1", "", "", `"fix_by":17`)
	check(200, "team", "/exposures?after=d%2FA", "", "", `"exposures":[]`)
	check(422, "team", "/exposures?after=d%2F", "", "", "validation_failed")
	check(409, "o", "/tokens", "reuse", `{"role":"feed","token":"s","day":500}`, "token_taken")
	check(200, "o", "/deployments/d/changes", "crit", `{"criticality":1,"day":11}`, `"criticality":1`)
	check(200, "o", "/summary", "", "", `"risk":900`)
	check(409, "s2", route, "late", scan, "stale_time")
}
func TestConcurrentRetries(test *testing.T) {
	srv := start(test.TempDir() + "/journal")
	defer srv.file.Close()
	if call(srv, "", "/_test/reset", "", []byte(config)).status != 204 {
		test.Fatal("reset")
	}
	body := []byte(`{"package":"a","version":"1.0.0","day":1}`)
	var group sync.WaitGroup
	for index := 0; index < 50; index++ {
		group.Add(1)
		go func() {
			defer group.Done()
			if call(srv, "f", "/releases", "key", body).status != 201 {
				test.Error("retry")
			}
		}()
	}
	group.Wait()
	for _, bad := range []string{`{"package":"a","day":1,"day":2,"version":"1.0.0"}`, `{"package":"a","version":"1.0.0","day":1.0}`, `{"day":1,"version":"1.0.0","package":"a","extra":null}`} {
		if call(srv, "f", "/releases", "key", []byte(bad)).status != 422 {
			test.Error(bad)
		}
	}
	if len(srv.fleet.keys) != 1 || bytes.Count(srv.history, []byte{'\n'}) != 2 {
		test.Fatal("extra mutations")
	}
}
func TestTransportValidation(test *testing.T) {
	srv := start(test.TempDir() + "/journal")
	defer func() { srv.file.Close() }()
	call(srv, "", "/_test/reset", "", []byte(config))
	for token, status := range map[string]int{"o": 422, "team": 422, "f": 403, "unknown": 401} {
		for _, query := range []string{"after=a;b", "after=%zz", "limit=2;3"} {
			if got := call(srv, token, "/exposures?"+query, "", nil); got.status != status {
				test.Errorf("%s %s: %d", token, query, got.status)
			}
		}
	}
	if call(srv, "f", "/releases", "first", []byte(`{"package":"z","version":"1.9.0","day":0}`)).status != 201 {
		test.Fatal("release")
	}
	export := func() []byte { return call(srv, "", "/_test/export", "", nil).body }
	before := export()
	var doc snapshot
	json.Unmarshal(before, &doc)
	for _, bad := range []string{"bad\x01key", "bad\x7fkey", " trailing", "end\t"} {
		for _, original := range []string{"first", "f"} {
			if original == "f" && bad == " trailing" {
				continue
			}
			journal := bytes.ReplaceAll(doc.Journal, encode(original), encode(bad))
			res := call(srv, "", "/_test/import", "", encode(snapshot{journal, checksum(journal)}))
			if res.status != 422 || !bytes.Equal(before, export()) {
				test.Errorf("%q as %q: %d", original, bad, res.status)
			}
		}
	}
	journal := bytes.ReplaceAll(doc.Journal, encode("first"), encode("ok\t世界"))
	if call(srv, "", "/_test/import", "", encode(snapshot{journal, checksum(journal)})).status != 204 {
		test.Error("valid key rejected")
	}
}
func TestVolume(test *testing.T) {
	if os.Getenv("VOLUME") == "" {
		test.Skip()
	}
	srv := start(test.TempDir() + "/journal")
	defer func() { srv.file.Close() }()
	var deps, packages, teams []obj
	for index := 0; index < 20; index++ {
		teams = append(teams, obj{"team_id": fmt.Sprintf("t%d", index), "token": fmt.Sprintf("token%d", index)})
	}
	for index := 0; index < 300; index++ {
		deps = append(deps, obj{"team_id": fmt.Sprintf("t%d", index%20), "deployment_id": fmt.Sprint(index), "windows": []int{0, 1, 2, 3, 4, 5, 6}, "criticality": 5})
	}
	for index := 0; index < 30; index++ {
		packages = append(packages, obj{"package": fmt.Sprintf("pkg-%d", index), "version": "0.0.0"})
	}
	body := decode([]byte(config)).(obj)
	body["deployments"] = deps
	body["teams"] = teams
	var serial int
	maxima := map[string]time.Duration{}
	send := func(token, path string, value any) []byte {
		serial++
		var data []byte
		if value != nil {
			data = encode(value)
		}
		begin := time.Now()
		res := call(srv, token, path, fmt.Sprint(serial), data)
		elapsed := time.Since(begin)
		if res.status >= 300 {
			test.Fatalf("%s %d %.100s", path, res.status, res.body)
		}
		if token == "s" {
			path = "scans"
		}
		maxima[path] = max(maxima[path], elapsed)
		return res.body
	}
	send("", "/_test/reset", body)
	for index := 0; index < 200; index++ {
		send("f", "/releases", obj{"package": fmt.Sprintf("pkg-%d", index%100), "version": fmt.Sprintf("%d.0.0", index/100), "day": 0})
	}
	for day := 0; day < 180; day++ {
		for index := day + 200; index < 3000; index += 180 {
			send("f", "/releases", obj{"package": fmt.Sprintf("pkg-%d", index%100), "version": fmt.Sprintf("%d.0.0", index/100), "day": day})
		}
		for index := day; index < 600; index += 180 {
			send("f", "/advisories", obj{"advisory_id": fmt.Sprint(index), "package": fmt.Sprintf("pkg-%d", index%30), "day": day, "severity": 90, "likelihood": 100, "ranges": []obj{{"introduced": nil, "fixed": "28.0.0"}}})
		}
		{
			for index := 0; index < 300; index++ {
				packages[0]["version"] = fmt.Sprintf("%d.0.0", day%2)
				send("s", fmt.Sprintf("/deployments/%d/scans", index), obj{"day": day, "packages": packages})
			}
		}
		send("o", "/plans", obj{"day": day, "slots": 200})
		send("o", "/summary", nil)
	}
	begin := time.Now()
	var group sync.WaitGroup
	for index := 0; index < 50; index++ {
		group.Add(1)
		go func() {
			defer group.Done()
			if call(srv, "o", "/exposures?limit=500", "", nil).status != 200 {
				test.Error("read")
			}
		}()
	}
	group.Wait()
	test.Log("50 reads", time.Since(begin))
	export := send("", "/_test/export", nil)
	test.Log(len(export), maxima)
	begin = time.Now()
	res := call(srv, "", "/_test/import", "", export)
	test.Log("import", res.status, time.Since(begin))
	if res.status != 204 || time.Since(begin) > 10*time.Second {
		test.Fail()
	}
	for route, duration := range maxima {
		if duration > time.Second && route != "/_test/reset" {
			test.Errorf("%s took %s", route, duration)
		}
	}
	before := call(srv, "o", "/summary", "", nil)
	srv.file.Close()
	begin = time.Now()
	srv = start(srv.path)
	after := call(srv, "o", "/summary", "", nil)
	test.Log("restart", time.Since(begin), string(after.body))
	if !bytes.Equal(before.body, after.body) || after.status != 200 || time.Since(begin) > 60*time.Second {
		test.Fail()
	}
}
