package main

import (
	"math/big"
	"net/url"
	"slices"
	"sort"
	"strconv"
	"strings"
)

func (fleet *state) summary() response {
	total, overdue, exploited, risk := 0, 0, 0, 0
	for _, dep := range fleet.deps {
		total += len(dep.open)
		for _, exp := range dep.open {
			if exp.adv.exploited {
				exploited++
			}
			if fleet.day.Cmp(exp.fix) > 0 {
				overdue++
			}
			risk += dep.critical * exp.weight(fleet.day)
		}
	}
	return reply(200, obj{"day": fleet.day, "open_exposures": total, "overdue": overdue, "exploited_open": exploited, "risk": risk})
}
func (fleet *state) exposures(who caller, query url.Values) response {
	names := fleet.names
	if query.Has("deployment_id") {
		name := query.Get("deployment_id")
		dep := fleet.deps[name]
		if dep == nil || who.role == "team" && dep.team != who.team {
			return missing()
		}
		names = []string{name}
	}
	for _, values := range query {
		require(len(values) == 1)
	}
	limit := 100
	if query.Has("limit") {
		value := query.Get("limit")
		require(strings.Trim(value, "0123456789") == "")
		num, err := strconv.Atoi(value)
		require(err == nil && num >= 1 && num <= 500)
		limit = num
	}
	first, last := "", ""
	if query.Has("after") {
		parts := strings.Split(query.Get("after"), "/")
		require(len(parts) == 2)
		first, last = id(parts[0]), id(parts[1])
	}
	items := make([]obj, 0, limit)
	for _, name := range names {
		dep := fleet.deps[name]
		if name < first || who.role == "team" && dep.team != who.team {
			continue
		}
		if dep.ordered == nil {
			dep.ordered = make([]string, 0, len(dep.open))
			for label := range dep.open {
				dep.ordered = append(dep.ordered, label)
			}
			sort.Strings(dep.ordered)
		}
		for _, label := range dep.ordered {
			if name == first && label <= last {
				continue
			}
			if len(items) == limit {
				return reply(200, obj{"exposures": items, "has_more": true})
			}
			exp := dep.open[label]
			pack := exp.adv.pack
			items = append(items, obj{"deployment_id": name, "advisory_id": label, "package": pack, "version": dep.running[pack].str, "opened_day": exp.opened, "fix_by": exp.fix, "exploited": exp.adv.exploited, "overdue": fleet.day.Cmp(exp.fix) > 0})
		}
	}
	return reply(200, obj{"exposures": items, "has_more": false})
}

type band struct{ start, end int }
type options struct {
	versions []release
	bands    map[*advisory][]band
}

func (fleet *state) options(pack string) options {
	versions := fleet.sorted[pack]
	if versions == nil {
		for _, rel := range fleet.releases[pack] {
			versions = append(versions, rel)
		}
		sort.Slice(versions, func(left, right int) bool { return versions[left].ver.less(versions[right].ver) })
		fleet.sorted[pack] = versions
	}
	index := func(ver version) int {
		return sort.Search(len(versions), func(pos int) bool { return !versions[pos].ver.less(ver) })
	}
	result := options{versions, map[*advisory][]band{}}
	for _, adv := range fleet.byPack[pack] {
		var spans []band
		for _, span := range adv.ranges {
			spans = append(spans, band{index(span.start), index(span.end)})
		}
		sort.Slice(spans, func(left, right int) bool { return spans[left].start < spans[right].start })
		var merged []band
		for _, span := range spans {
			last := len(merged) - 1
			if last >= 0 && merged[last].end >= span.start {
				merged[last].end = max(merged[last].end, span.end)
			} else {
				merged = append(merged, span)
			}
		}
		result.bands[adv] = merged
	}
	return result
}

type change struct{ risk, open int }
type choice struct {
	dep, pack, ver string
	gain           int
}

func (opts options) best(dep *deployment, pack string, day *big.Int) choice {
	current := dep.running[pack]
	diff := make([]change, len(opts.versions)+1)
	before, count := 0, 0
	for adv, spans := range opts.bands {
		exp, open := dep.open[adv.name]
		cost := adv.severity
		if adv.exploited {
			cost *= 10
		}
		if open {
			cost = exp.weight(day)
			before += cost
			count++
		}
		for _, span := range spans {
			diff[span.start].risk += cost
			diff[span.end].risk -= cost
			if open {
				diff[span.start].open++
				diff[span.end].open--
			}
		}
	}
	var best choice
	var after change
	for index, rel := range opts.versions {
		after.risk += diff[index].risk
		after.open += diff[index].open
		if !current.ver.less(rel.ver) || after.open == count {
			continue
		}
		gain := before - after.risk
		if best.ver == "" || gain >= best.gain {
			best = choice{dep.name, pack, rel.str, gain}
		}
	}
	return best
}
func (fleet *state) plan(day *big.Int, slots int) response {
	weekday := int(new(big.Int).Mod(day, big.NewInt(7)).Int64())
	cache := map[string]options{}
	type profile struct{ pack, version, late string }
	decisions := map[profile]choice{}
	var choices []choice
	for _, dep := range fleet.deps {
		if slots == 0 || !slices.Contains(dep.windows, weekday) {
			continue
		}
		for pack, rel := range dep.running {
			advs := fleet.byPack[pack]
			if len(advs) == 0 {
				continue
			}
			late := make([]byte, (len(advs)+7)/8)
			affected := false
			for index, adv := range advs {
				if exp, ok := dep.open[adv.name]; ok {
					affected = true
					if day.Cmp(exp.fix) > 0 {
						late[index/8] |= 1 << (index % 8)
					}
				}
			}
			if !affected {
				continue
			}
			group := profile{pack, rel.str, string(late)}
			candidate, seen := decisions[group]
			if !seen {
				opts, ok := cache[pack]
				if !ok {
					opts = fleet.options(pack)
					cache[pack] = opts
				}
				candidate = opts.best(dep, pack, day)
				decisions[group] = candidate
			}
			candidate.dep = dep.name
			candidate.gain *= dep.critical
			if candidate.ver != "" {
				choices = append(choices, candidate)
			}
		}
	}
	sort.Slice(choices, func(left, right int) bool {
		one, two := choices[left], choices[right]
		if one.gain != two.gain {
			return one.gain > two.gain
		}
		if one.dep != two.dep {
			return one.dep < two.dep
		}
		return one.pack < two.pack
	})
	upgrades := make([]obj, 0, slots)
	for _, item := range choices[:min(slots, len(choices))] {
		upgrades = append(upgrades, obj{"deployment_id": item.dep, "package": item.pack, "version": item.ver})
	}
	return reply(201, obj{"plan": obj{"day": day, "slots": slots, "upgrades": upgrades}})
}
