package main

import (
	"encoding/json"
	"math/big"
	"regexp"
	"sort"
	"strconv"
	"strings"
)

type obj = map[string]any
type version [3]int

func (v version) less(w version) bool {
	for index, value := range v {
		if value != w[index] {
			return value < w[index]
		}
	}
	return false
}

var idPattern = regexp.MustCompile(`^[A-Za-z0-9_.:-]{1,64}$`)
var pkgPattern = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,63}$`)
var verPattern = regexp.MustCompile(`^(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})$`)

type invalid struct{}

func require(ok bool) {
	if !ok {
		panic(invalid{})
	}
}
func fields(value any, names ...string) obj {
	data, ok := value.(obj)
	require(ok && len(data) == len(names))
	for _, name := range names {
		_, ok = data[name]
		require(ok)
	}
	return data
}
func text(value any) string { str, ok := value.(string); require(ok && str != ""); return str }
func id(value any) string   { str := text(value); require(idPattern.MatchString(str)); return str }
func pkg(value any) string  { str := text(value); require(pkgPattern.MatchString(str)); return str }
func list(value any) []any  { items, ok := value.([]any); require(ok); return items }
func number(value any, low, high int) int {
	num, ok := value.(json.Number)
	require(ok)
	val, err := strconv.Atoi(string(num))
	require(err == nil && val >= low && val <= high)
	return val
}
func dayOf(value any) *big.Int {
	num, ok := value.(json.Number)
	require(ok)
	day, ok := new(big.Int).SetString(string(num), 10)
	require(ok && day.Sign() >= 0)
	return day
}
func parseVersion(value any) version {
	str := text(value)
	require(verPattern.MatchString(str))
	var result version
	for index, part := range strings.Split(str, ".") {
		result[index], _ = strconv.Atoi(part)
	}
	return result
}
func windows(value any) []int {
	days := list(value)
	require(len(days) > 0)
	var result []int
	var used [7]bool
	for _, entry := range days {
		day := number(entry, 0, 6)
		require(!used[day])
		used[day] = true
		result = append(result, day)
	}
	return result
}

type interval struct{ start, end version }
type advisory struct {
	data            obj
	name, pack      string
	severity, delay int
	ranges          []interval
	exploited       bool
}

func (adv *advisory) affects(ver version) bool {
	for _, span := range adv.ranges {
		if !ver.less(span.start) && ver.less(span.end) {
			return true
		}
	}
	return false
}
func newAdvisory(body obj, day *big.Int) *advisory {
	fields(body, "advisory_id", "package", "ranges", "severity", "likelihood", "day")
	adv := &advisory{name: id(body["advisory_id"]), pack: pkg(body["package"]), severity: number(body["severity"], 0, 100)}
	number(body["likelihood"], 0, 1000)
	ranges := list(body["ranges"])
	require(len(ranges) >= 1 && len(ranges) <= 10)
	for _, entry := range ranges {
		item := fields(entry, "introduced", "fixed")
		span := interval{end: version{1000000000}}
		if item["introduced"] != nil {
			span.start = parseVersion(item["introduced"])
		}
		if item["fixed"] != nil {
			span.end = parseVersion(item["fixed"])
			if item["introduced"] != nil {
				require(span.start.less(span.end))
			}
		}
		adv.ranges = append(adv.ranges, span)
	}
	switch {
	case adv.severity >= 90:
		adv.delay = 7
	case adv.severity >= 70:
		adv.delay = 30
	case adv.severity >= 40:
		adv.delay = 90
	default:
		adv.delay = 180
	}
	adv.data = obj{"advisory_id": adv.name, "package": adv.pack, "ranges": ranges, "severity": adv.severity, "likelihood": body["likelihood"], "published_day": day, "exploited_day": nil}
	return adv
}

type release struct {
	str string
	ver version
}
type exposure struct {
	adv         *advisory
	opened, fix *big.Int
}

func (exp exposure) weight(day *big.Int) int {
	weight := exp.adv.severity
	if exp.adv.exploited {
		weight *= 10
	}
	if day.Cmp(exp.fix) > 0 {
		weight *= 5
	}
	return weight
}

type deployment struct {
	name, team string
	critical   int
	windows    []int
	scan       *big.Int
	running    map[string]release
	open       map[string]exposure
	ordered    []string
}

type installed struct {
	Name    string `json:"package"`
	Version string `json:"version"`
}

func (dep *deployment) data() obj {
	packages := make([]installed, 0, len(dep.running))
	for name, rel := range dep.running {
		packages = append(packages, installed{name, rel.str})
	}
	sort.Slice(packages, func(left, right int) bool {
		return packages[left].Name < packages[right].Name
	})
	return obj{"deployment_id": dep.name, "team_id": dep.team, "criticality": dep.critical, "windows": dep.windows, "packages": packages, "last_scan_day": dep.scan}
}
func (dep *deployment) update(adv *advisory, day *big.Int) {
	rel, runs := dep.running[adv.pack]
	_, open := dep.open[adv.name]
	affected := runs && adv.affects(rel.ver)
	if affected == open {
		return
	}
	dep.ordered = nil
	if affected {
		dep.open[adv.name] = exposure{adv, day, new(big.Int).Add(day, big.NewInt(int64(adv.delay)))}
	} else {
		delete(dep.open, adv.name)
	}
}

type caller struct{ role, team string }
type state struct {
	day      *big.Int
	tokens   map[string]caller
	current  map[caller]string
	deps     map[string]*deployment
	names    []string
	advs     map[string]*advisory
	byPack   map[string][]*advisory
	releases map[string]map[string]release
	sorted   map[string][]release
	planned  bool
	keys     map[key]saved
}

func reset(value any) *state {
	body := fields(value, "teams", "deployments", "feed_token", "scanner_token", "ops_token")
	fleet := &state{day: big.NewInt(0), tokens: map[string]caller{}, current: map[caller]string{}, deps: map[string]*deployment{}, advs: map[string]*advisory{}, byPack: map[string][]*advisory{}, releases: map[string]map[string]release{}, sorted: map[string][]release{}, keys: map[key]saved{}}
	add := func(who caller, token string) {
		require(fleet.tokens[token].role == "" && fleet.current[who] == "")
		fleet.tokens[token] = who
		fleet.current[who] = token
	}
	for _, role := range []string{"feed", "scanner", "ops"} {
		add(caller{role, ""}, text(body[role+"_token"]))
	}
	for _, entry := range list(body["teams"]) {
		item := fields(entry, "team_id", "token")
		add(caller{"team", id(item["team_id"])}, text(item["token"]))
	}
	for _, entry := range list(body["deployments"]) {
		item := fields(entry, "deployment_id", "team_id", "criticality", "windows")
		name, team := id(item["deployment_id"]), id(item["team_id"])
		require(fleet.deps[name] == nil && fleet.current[caller{"team", team}] != "" && fleet.current[caller{"team", name}] == "")
		fleet.deps[name] = &deployment{name: name, team: team, critical: number(item["criticality"], 1, 5), windows: windows(item["windows"]), open: map[string]exposure{}}
		fleet.names = append(fleet.names, name)
	}
	sort.Strings(fleet.names)
	return fleet
}
