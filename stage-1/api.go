package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"io"
	"math/big"
	"net/url"
	"strings"
	"unicode/utf8"
)

type response struct {
	status int
	body   []byte
}

func encode(value any) []byte {
	data, err := json.Marshal(value)
	if err != nil {
		panic(err)
	}
	return data
}
func reply(status int, value any) response { return response{status, encode(value)} }
func failure(status int, code string) response {
	return reply(status, obj{"error": obj{"code": code, "message": strings.ReplaceAll(code, "_", " ")}})
}
func missing() response             { return failure(404, "not_found") }
func conflict(code string) response { return failure(409, code) }
func validation(result *response) {
	if reason := recover(); reason != nil {
		if _, ok := reason.(invalid); !ok {
			panic(reason)
		}
		*result = failure(422, "validation_failed")
	}
}
func fieldCount(value any) int {
	count := 0
	switch item := value.(type) {
	case obj:
		count = len(item)
		for _, child := range item {
			count += fieldCount(child)
		}
	case []any:
		for _, child := range item {
			count += fieldCount(child)
		}
	}
	return count
}
func uniqueFields(data []byte, expected int) bool {
	quoted := false
	for index := 0; index < len(data); index++ {
		switch data[index] {
		case '\\':
			index++
		case '"':
			quoted = !quoted
		case ':':
			if !quoted {
				expected--
			}
		}
	}
	return expected == 0
}
func decode(data []byte) any {
	require(utf8.Valid(data))
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.UseNumber()
	var value any
	require(dec.Decode(&value) == nil && dec.Decode(new(any)) == io.EOF)
	require(uniqueFields(data, fieldCount(value)))
	return value
}

type key struct {
	who  caller
	name string
}
type saved struct {
	path   string
	hash   [32]byte
	result response
}
type event struct {
	Token, Path, Key string
	Body             json.RawMessage
}

func route(path string) (string, string) {
	parts := strings.Split(path, "/")
	if len(parts) < 2 || parts[0] != "" {
		return "", ""
	}
	if len(parts) == 2 {
		return parts[1], ""
	}
	if len(parts) == 3 && (parts[1] == "deployments" || parts[1] == "advisories") {
		return parts[1], parts[2]
	}
	if len(parts) == 4 && ((parts[1] == "deployments" && (parts[3] == "changes" || parts[3] == "scans")) || (parts[1] == "advisories" && parts[3] == "exploited")) {
		return parts[3], parts[2]
	}
	return "", ""
}
func (fleet *state) scanBody(ev *event, replay bool) (*big.Int, map[string]release) {
	var compact string
	if replay {
		require(json.Unmarshal(ev.Body, &compact) == nil && bytes.Equal(encode(compact), ev.Body))
	} else {
		body := fields(decode(ev.Body), "day", "packages")
		var builder strings.Builder
		builder.WriteString(dayOf(body["day"]).String())
		for _, value := range list(body["packages"]) {
			item := fields(value, "package", "version")
			builder.WriteByte(',')
			builder.WriteString(pkg(item["package"]))
			builder.WriteByte(':')
			parseVersion(item["version"])
			builder.WriteString(text(item["version"]))
		}
		compact = builder.String()
		ev.Body = encode(compact)
	}
	parts := strings.Split(compact, ",")
	day := dayOf(json.Number(parts[0]))
	require(day.String() == parts[0])
	running := make(map[string]release, len(parts)-1)
	for _, pair := range parts[1:] {
		name, str, ok := strings.Cut(pair, ":")
		require(ok && running[name].str == "")
		rel, known := fleet.releases[name][str]
		if !known {
			pkg(name)
			rel = release{str, parseVersion(str)}
		}
		running[name] = rel
	}
	return day, running
}
func validHeader(value string) bool {
	if value == "" || !utf8.ValidString(value) || strings.Trim(value, " \t") != value {
		return false
	}
	for index := 0; index < len(value); index++ {
		char := value[index]
		if char == 127 || char < 32 && char != '\t' {
			return false
		}
	}
	return true
}
func (fleet *state) request(post bool, ev *event, rawQuery string, replay bool) (result response, record bool) {
	defer validation(&result)
	who := fleet.tokens[ev.Token]
	if who.role == "" || fleet.current[who] != ev.Token || !validHeader("Bearer "+ev.Token) {
		return failure(401, "unauthenticated"), false
	}
	action, target := route(ev.Path)
	allowed := "ops"
	if post {
		switch action {
		case "releases", "exploited":
			allowed = "feed"
		case "advisories":
			if target != "" {
				return missing(), false
			}
			allowed = "feed"
		case "scans":
			allowed = "scanner"
		case "changes", "plans", "tokens":
		default:
			return missing(), false
		}
	} else {
		switch action {
		case "deployments", "exposures":
			if who.role == "team" {
				allowed = "team"
			}
		case "summary", "advisories":
		default:
			return missing(), false
		}
	}
	if who.role != allowed {
		return failure(403, "forbidden"), false
	}
	dep, adv := fleet.deps[target], fleet.advs[target]
	if action == "deployments" || action == "scans" || action == "changes" {
		if dep == nil || who.role == "team" && dep.team != who.team {
			return missing(), false
		}
	}
	if action == "exploited" || !post && action == "advisories" {
		if adv == nil {
			return missing(), false
		}
	}
	if !post {
		require(len(ev.Body) == 0)
		switch action {
		case "deployments":
			return reply(200, obj{"deployment": dep.data()}), false
		case "advisories":
			return reply(200, obj{"advisory": adv.data}), false
		case "summary":
			return fleet.summary(), false
		default:
			query, err := url.ParseQuery(rawQuery)
			require(err == nil)
			return fleet.exposures(who, query), false
		}
	}
	require(validHeader(ev.Key) && utf8.RuneCountInString(ev.Key) <= 200)
	var body obj
	var day *big.Int
	var running map[string]release
	if action == "scans" {
		day, running = fleet.scanBody(ev, replay)
	} else {
		var ok bool
		body, ok = decode(ev.Body).(obj)
		require(ok)
		day = dayOf(body["day"])
		ev.Body = encode(body)
	}
	var apply func() response
	switch action {
	case "releases":
		fields(body, "package", "version", "day")
		pack := pkg(body["package"])
		rel := release{text(body["version"]), parseVersion(body["version"])}
		apply = func() response {
			if _, ok := fleet.releases[pack][rel.str]; ok {
				return conflict("already_released")
			}
			if fleet.releases[pack] == nil {
				fleet.releases[pack] = map[string]release{}
			}
			fleet.releases[pack][rel.str] = rel
			delete(fleet.sorted, pack)
			return reply(201, obj{"release": body})
		}
	case "advisories":
		fresh := newAdvisory(body, day)
		apply = func() response {
			if fleet.advs[fresh.name] != nil {
				return conflict("already_exists")
			}
			fleet.advs[fresh.name] = fresh
			fleet.byPack[fresh.pack] = append(fleet.byPack[fresh.pack], fresh)
			for _, item := range fleet.deps {
				item.update(fresh, day)
			}
			return reply(201, obj{"advisory": fresh.data})
		}
	case "exploited":
		fields(body, "day")
		apply = func() response {
			if adv.exploited {
				return conflict("already_exploited")
			}
			adv.exploited = true
			adv.data["exploited_day"] = day
			return reply(200, obj{"advisory": adv.data})
		}
	case "scans":
		apply = func() response {
			for name, rel := range running {
				if _, ok := fleet.releases[name][rel.str]; !ok {
					return conflict("unknown_release")
				}
			}
			old := dep.running
			dep.scan = day
			dep.running = running
			for name, rel := range old {
				if rel != running[name] {
					for _, item := range fleet.byPack[name] {
						dep.update(item, day)
					}
				}
			}
			for name := range running {
				if _, ok := old[name]; !ok {
					for _, item := range fleet.byPack[name] {
						dep.update(item, day)
					}
				}
			}
			return reply(200, obj{"deployment": dep.data()})
		}
	case "changes":
		require(len(body) > 1)
		var critical int
		var days []int
		for name, value := range body {
			switch name {
			case "criticality":
				critical = number(value, 1, 5)
			case "windows":
				days = windows(value)
			case "day":
			default:
				require(false)
			}
		}
		apply = func() response {
			if critical != 0 {
				dep.critical = critical
			}
			if days != nil {
				dep.windows = days
			}
			return reply(200, obj{"deployment": dep.data()})
		}
	case "tokens":
		token := text(body["token"])
		var owner caller
		if role, ok := body["role"]; ok {
			fields(body, "role", "token", "day")
			require(role == "feed" || role == "scanner")
			owner.role = text(role)
		} else {
			fields(body, "team_id", "token", "day")
			owner = caller{"team", id(body["team_id"])}
		}
		apply = func() response {
			if fleet.current[owner] == "" {
				return missing()
			}
			if fleet.tokens[token].role != "" {
				return conflict("token_taken")
			}
			fleet.current[owner] = token
			fleet.tokens[token] = owner
			answer := obj{"day": day}
			if owner.team != "" {
				answer["team_id"] = owner.team
			} else {
				answer["role"] = owner.role
			}
			return reply(200, obj{"token": answer})
		}
	case "plans":
		fields(body, "day", "slots")
		slots := number(body["slots"], 0, 1000)
		apply = func() response {
			if fleet.planned && day.Cmp(fleet.day) == 0 {
				return conflict("already_planned")
			}
			return fleet.plan(day, slots)
		}
	}
	hash := sha256.Sum256(ev.Body)
	scope := key{who, ev.Key}
	if previous, ok := fleet.keys[scope]; ok {
		if previous.path != ev.Path || previous.hash != hash {
			return conflict("idempotency_key_reuse"), false
		}
		return previous.result, false
	}
	comparison := day.Cmp(fleet.day)
	if comparison < 0 {
		result = conflict("stale_time")
	} else {
		result = apply()
		if result.status < 300 {
			if comparison > 0 {
				fleet.planned = false
			}
			if action == "plans" {
				fleet.planned = true
			}
			fleet.day = day
		}
	}
	fleet.keys[scope] = saved{ev.Path, hash, result}
	return result, true
}
