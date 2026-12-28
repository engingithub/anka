"""Exhaust the one-shot AT07 colored net using the Kleis arc table."""
from collections import Counter, deque
from pathlib import Path
import json
import re


def require(condition, message):
    if not condition:
        raise SystemExit('AT07: ' + message)


def net(source):
    places = {name: 1 << int(i) for i, name in
              re.findall(r'^// place (\d+) (\w+)$', source, re.M)}
    require(len(places) == 31 and set(places.values()) == {1 << i for i in range(31)},
            'bad place table')
    initial, = re.findall(r'^define pn_initial\(\) = at_u\((\d+)\)$', source, re.M)
    pattern = (r'^// ([\w ]+) -> ([\w ]+)\n'
               r'define pn_(\w+)\(\) = PNArc\(at_u\((\d+)\),at_u\((\d+)\),at_u\((\d+)\)\)$')
    arcs = {}
    for before, after, name, p, q, e in re.findall(pattern, source, re.M):
        for labels, bits in ((before, p), (after, q)):
            require(sum(places[x] for x in labels.split()) == int(bits)
                    and len(set(labels.split())) == len(labels.split()), name + ' arc mismatch')
        arcs[name] = int(p), int(q), int(e)
    require(len(arcs) == source.count('= PNArc(at_u(') == 23, 'bad arc inventory')
    return places, int(initial), arcs


def explore(source):
    places, initial, arcs = net(source)
    # (marking, replicated-byte payload, SC rank, last writer, DMA snapshot)
    start = (initial, 0, 0, 0, None)
    paths = {start: ()}
    queue = deque([start])
    edges = {}
    coverage = Counter()
    reads = set()
    terminal = 0
    unit = 0x0101010101010101
    groups = ['live closing retired clean reused', 'valid revoked', 'idle busy']
    for actor in 'abid':
        groups.append(' '.join(actor + '_' + x for x in ['ready', 'pin', 'ok', 'stop'])
                      + (' d_cancel' if actor == 'd' else ''))
    while queue:
        state = queue.popleft()
        m, word, rank, writer, sample = state
        here = paths[state]
        out = edges[state] = {}

        def has(place):
            return bool(m & places[place])

        def check(ok, reason):
            if not ok:
                raise SystemExit('AT07: ' + reason + ' after ' + ' '.join(here))

        for group in groups:
            check(sum(map(has, group.split())) == 1, group)
        for a in 'abid':
            pinned = has(a + '_pin') or (a == 'd' and has('d_cancel'))
            check(has(a + '_free') != pinned, 'pin accounting ' + a)
            check(not pinned or has('live') or has('closing'), 'early retirement')
        check(has('running') != has('i_pin'), 'interrupt ownership')
        total = sum(2**j for j, a in enumerate('abi') if has(a + '_ok'))
        scrubbed = has('clean') or has('reused')
        check(word == (0 if scrubbed else total * unit), 'lost update or torn word')
        check((sample is not None) == has('d_ok'), 'DMA observation')
        check(rank == sum(has(a + '_ok') for a in 'abid'), 'duplicate or missing rank')
        check(writer <= rank and (writer == 0) == (word == 0), 'writer rank')
        for name, (p, q, effect) in arcs.items():
            if m & p != p:
                continue
            rest = m & ~p
            check(not rest & q, 'unsafe output ' + name)
            new = rest | q
            w, r, last, seen = word, rank, writer, sample
            if name.endswith('_issue'):
                check(has('live') and has('valid'), 'late issue')
            if name.startswith('a_'):
                check(has('running'), 'interrupted core advanced')
            if name.endswith('_commit'):
                check(has('valid') and (has('live') or has('closing')) and has('idle'),
                      'stale or blocked commit')
                check(effect == 1 << 'abid'.index(name[0]), 'wrong actor effect')
                r += 1
                if effect == 8:
                    check(sample is None and word == total * unit, 'duplicate or torn read')
                    seen = (word, writer)
                    reads.add(total)
                else:
                    w += effect * unit
                    last = r
            elif name == 'scrub':
                check(has('retired') and effect == 16, 'invalid scrub')
                w = last = 0
            else:
                check(effect == 0, 'spurious operand effect')
            if name == 'reuse':
                check(has('clean') and word == 0, 'dirty reuse')
            for a in 'abid':
                if has(a + '_ok') or has(a + '_stop'):
                    check(not (new ^ m) & (places[a + '_ok'] | places[a + '_stop']),
                          'terminal ticket changed')
            nxt = (new, w, r, last, seen)
            out[name] = nxt
            coverage[name] += 1
            if nxt not in paths:
                paths[nxt] = here + (name,)
                queue.append(nxt)
        if not out:
            check(has('reused'), 'nonterminal deadlock')
            terminal += 1
    require(set(coverage) == set(arcs) and reads == set(range(8)) and terminal,
            'missing firing, read value or terminal')

    # Contract idle/busy pairs. Acyclic quotient proves that these are
    # the only possible infinite runs. Check fairness on every such pair.
    def component(s):
        return (s[0] & ~(places['idle'] | places['busy']),) + s[1:]

    dag = {component(s): set() for s in edges}
    cycles = weak = 0
    witness = None
    for state, out in edges.items():
        for name, nxt in out.items():
            if name in ('steal', 'yield'):
                require(component(state) == component(nxt), 'arbiter changed data')
            else:
                dag[component(state)].add(component(nxt))
        if 'steal' in out:
            busy = edges[out['steal']]
            require(busy.get('yield') == state, 'broken interference cycle')
            cycles += 1
            # Strong fairness requires any infinitely often enabled exit.
            require((out.keys() | busy.keys()) - {'steal', 'yield'}, 'strongly fair livelock')
            if not out.keys() & busy.keys():
                weak += 1
                if witness is None:
                    witness = dict(prefix=paths[state], repeat=['steal', 'yield'],
                                   intermittent=sorted(out.keys() - {'steal'}))
    indegree = Counter(v for targets in dag.values() for v in targets)
    roots = deque(x for x in dag if not indegree[x])
    visited = 0
    while roots:
        visited += 1
        for v in dag[roots.popleft()]:
            indegree[v] -= 1
            if not indegree[v]:
                roots.append(v)
    require(visited == len(dag) and weak, 'unexpected cycle structure')
    return dict(states=len(edges), edges=sum(coverage.values()), firings=dict(coverage),
                terminal=terminal, deadlocks=0, dma_values=sorted(reads),
                arbitration_cycles=cycles, weakly_fair_cycles=weak,
                strongly_fair_cycles=0, starvation=witness)


# Prefix, allowed transitions and expected editor state/edge counts.
VIEWS = {
    'arbitration': ('a_issue close', 'a_pin_commit steal yield retire', 6, 8),
    'credit': ('a_issue close', 'a_pin_commit steal yield retire', 9, 10),
    'dma': ('d_issue close', 'cancel confirm d_pin_commit d_cancel_commit retire scrub reuse', 6, 7),
    'irq': ('a_issue b_issue', 'i_issue i_pin_commit a_pin_commit b_pin_commit', 12, 18),
}


def projection(source, folder, tag, report=None):
    places, m, arcs = net(source)
    prefix, actions, states, count = VIEWS[tag]
    for name in prefix.split():
        p, q, _ = arcs[name]
        require(m & p == p, 'unreachable seed')
        m = (m & ~p) | q
    if tag == 'credit':
        # One extra input to steal. No transition replenishes it.
        places['credit'] = 1 << len(places)
        m |= places['credit']
        p, q, e = arcs['steal']
        arcs['steal'] = (p | places['credit'], q, e)
    raw = (folder / ('at07_' + tag + '.kleis')).read_text()
    components, nets = raw.split('define graph_components = ')[1].split('define graph_nets = ')
    components = json.loads(components)
    names = [c[0] for c in components]
    require(len(set(names)) == len(names), 'duplicate component')
    transitions = {c[0] for c in components if c[2] == 'Transition'}
    require(transitions == set(actions.split()), 'changed action set')
    visible = set(names) - transitions
    mask = sum(places[n] for n in visible)
    initial = sum(places[c[0]] * c[6][0] for c in components if c[0] in visible)
    require(initial == m & mask, tag + ' initial marking')
    ports = {'left', 'right', 'top', 'bottom'}
    pairs = []
    for _, ((a, x), (b, y)), _ in json.loads(nets):
        require(x in ports and y in ports, 'unknown port')
        pairs.append((a, b))
    expected = []
    for t in transitions:
        p, q, _ = arcs[t]
        expected.extend((n, t) for n in visible if places[n] & p)
        expected.extend((t, n) for n in visible if places[n] & q)
    require(sorted(pairs) == sorted(expected), tag + ' arc mismatch')
    # Hidden places must never disable an action offered by the editor.
    pending = [m]
    reached = {m}
    edges = set()
    while pending:
        u = pending.pop()
        for t in transitions:
            p, q, _ = arcs[t]
            if u & p & mask != p & mask:
                continue
            require(u & p == p and not (u & ~p & q), tag + ' spurious firing ' + t)
            v = (u & ~p) | q
            edges.add((u & mask, t, v & mask))
            if v not in reached:
                reached.add(v)
                pending.append(v)
    vectors = {u & mask for u in reached}
    require((len(vectors), len(edges)) == (states, count), tag + ' unexpected search size')
    if report:
        result = json.loads(report.read_text())
        require(result['limit'] is None and all(n['expanded'] for n in result['nodes']),
                tag + ' incomplete editor run')
        mapped = [sum(places.get(k, 0) * x for k, x in zip(names, n['state']))
                  for n in result['nodes']]
        require(len(mapped) == states and len(result['edges']) == count and mapped[0] == initial,
                tag + ' incomplete state or edge inventory')
        observed = {(mapped[e['from']], names[e['action']], mapped[e['to']])
                    for e in result['edges']}
        require(set(mapped) == vectors and observed == edges, tag + ' editor discrepancy')
    return dict(states=states, edges=count)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--reports', type=Path, help='optional saved Graph Editor exploration responses')
    args = parser.parse_args()
    root = Path('theories')
    src = (root / 'at07_net_core.kleis').read_text()
    result = explore(src)
    result['views'] = {
        tag: projection(src, root / 'graph-editor', tag,
                        args.reports / ('at07_' + tag + '.json') if args.reports else None)
        for tag in VIEWS}
    print(json.dumps(result, indent=2))
