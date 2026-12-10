"""Tiered UML class diagrams with straight or single-bend arrows (SDD detailed design).

* fixed tiers, top to bottom: controllers and scheduled / listener components, services, helper services and
  components called by a service, repositories / Feign clients / interfaces / external types, entities;
  a class implementing an interface sits one tier under it;
* every arrow is either one straight segment (vertical between tiers, horizontal inside a tier) or one bend
  (leave a side and drop onto the top of the target, or leave the bottom and run into a side of the target);
  arrows start and end as close to the middle of a side as the other arrows allow, keep clear of every box
  and of each other;
* the order inside the tiers, the alignment of the boxes and the tier of helper classes are searched to
  minimise crossings, bends, off-centre ports and the size of the diagram."""
import random

from cls_layout import box_lines, box_size, rel_kind, STYLE, esc

TG = 60            # vertical gap between two tiers
HG = 52            # horizontal gap between two boxes of a tier
HG_LINK = 76       # gap between two boxes joined by a horizontal arrow
HG_GROUP = 110     # gap between the boxes of two microservices
CROSS = 3000       # cost of one crossing
STEP = 13          # step between two candidate port positions
PORT_SEP = 20      # two arrows on one side of a box keep at least this far apart
EDGE_IN = 14       # a port keeps this far from a corner
MARGIN = 12        # clearance between an arrow and a box it does not touch
SEP = 12           # clearance between two parallel arrow segments
DATA = ("repository", "client", "interface", "external", "dto")
SVC = ("service", "component")

# starting points for diagrams the random search handles poorly: order inside the tiers and box anchors
HINTS = {
    "cls_assistant": {
        "order": ["ConversationRepository", "AnswerGenerator", "EmbeddingProvider", "ChunkRepository",
                  "QuestionPreparer", "OrderContextService", "AssistantService", "KnowledgeIndexer"],
        "anchor": {"AnswerGenerator": ("left", "AssistantService"), "ConversationRepository": ("left", "AssistantService"),
                   "EmbeddingProvider": ("right", "AssistantService"), "ChunkRepository": ("on", "KnowledgeIndexer")},
        # left edges: the two helpers under the service, the four dependencies beside them, the indexer over the
        # right part of ChunkRepository (one crossing is unavoidable: two callers share two dependencies)
        "x": {"ConversationRepository": 20, "AnswerGenerator": 406, "QuestionPreparer": 650, "OrderContextService": 946,
              "EmbeddingProvider": 1338, "ChunkRepository": 1689, "AssistantService": 749, "AssistantController": 744,
              "KnowledgeIndexer": 1880, "KnowledgeService": 2140, "KnowledgeAdminController": 2128},
    },
}


# ------------------------------------------------------------------ tiers
def compute_tiers(names, kind, E, raised):
    preds = {n: [] for n in names}
    for e in E:
        if not e["http"] and e["given"] not in ("impl", "assoc") and kind[e["a"]] in ("controller",) + SVC \
                and kind[e["b"]] in SVC:
            preds[e["b"]].append(e["a"])
    outs = {n: [e for e in E if e["a"] == n] for n in names}
    T, busy = {}, set()

    def t(n):
        if n in T:
            return T[n]
        if n in busy:                                   # cycle guard
            return 1
        busy.add(n)
        if kind[n] == "controller":
            v = 0
        else:
            ps = preds[n]
            if not ps:                                  # scheduler / listener calling a service: top tier
                v = 0 if kind[n] == "component" and any(kind[e["b"]] in SVC for e in outs[n]) else 1
            else:
                v = max(t(p) + 1 for p in ps)
                if raised.get(n) and v >= 2 and all(kind[p] in SVC for p in ps if t(p) == v - 1):
                    v -= 1
        T[n] = v
        busy.discard(n)
        return v
    for n in names:
        if kind[n] in ("controller",) + SVC:
            t(n)
    D = (max(T.values()) + 1) if T else 0
    impl_src = {e["a"] for e in E if e["given"] == "impl"}
    for n in names:
        if kind[n] in DATA:
            T[n] = D + 1 if n in impl_src else D
    for n in names:
        if kind[n] == "entity":
            T[n] = D + 1
    used = sorted(set(T.values()))
    remap = {v: i for i, v in enumerate(used)}
    return {n: remap[T[n]] for n in names}


def raisable(names, kind, E):
    """Helper classes that may move up into the tier of the service(s) calling them."""
    base = compute_tiers(names, kind, E, {})
    out = []
    for n in names:
        if kind[n] not in SVC:
            continue
        r = compute_tiers(names, kind, E, {n: True})
        if r[n] != base[n] or any(r[m] != base[m] for m in names if m != n):
            out.append(n)
    return out


def _isotonic(want, wts):
    blocks = []
    for v, w in zip(want, wts):
        blocks.append([v, w, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            v2, w2, c2 = blocks.pop()
            v1, w1, c1 = blocks.pop()
            blocks.append([(v1 * w1 + v2 * w2) / (w1 + w2), w1 + w2, c1 + c2])
    out = []
    for v, w, c in blocks:
        out += [v] * c
    return out


# ------------------------------------------------------------------ geometry helpers
def _hits(p, q, r, m):
    """axis-aligned segment p-q against rectangle r=(x0,y0,x1,y1) grown by m (open interior)."""
    x0, y0, x1, y1 = r[0] - m, r[1] - m, r[2] + m, r[3] + m
    if p[0] == q[0]:
        x = p[0]
        a, b = sorted((p[1], q[1]))
        return x0 < x < x1 and min(b, y1) - max(a, y0) > 0.01
    y = p[1]
    a, b = sorted((p[0], q[0]))
    return y0 < y < y1 and min(b, x1) - max(a, x0) > 0.01


def _segs(pts):
    return list(zip(pts, pts[1:]))


def _offsets(lo, hi, centre, kmax):
    """port positions in [lo, hi]: the centre first, then alternately right / left by STEP."""
    if lo > hi:
        return []
    c = min(max(centre, lo), hi)
    out = [c]
    for k in range(1, kmax + 1):
        for s in (1, -1):
            v = c + s * k * STEP
            if lo <= v <= hi:
                out.append(v)
    return out


class Layout:
    def __init__(self, names, kind, size, E, grp=None):
        self.names, self.kind, self.size, self.E = names, kind, size, E
        self.grp = grp or {n: 0 for n in names}
        self.nbr = {n: [] for n in names}
        self.remote = {n: [] for n in names}
        self.linked = set()
        for e in E:
            a, b = e["a"], e["b"]
            if a == b:
                continue
            if not e["http"]:
                self.nbr[a].append(b)
                self.nbr[b].append(a)
            else:
                self.remote[a].append(b)
            self.linked.add((a, b))
            self.linked.add((b, a))

    # ---------------------------------------------------------- placement
    def gap(self, u, v):
        if self.grp[u] != self.grp[v]:
            return HG_GROUP
        return HG_LINK if (u, v) in self.linked else HG

    def place(self, tiers, anchor, fixed=None):
        W = lambda n: self.size[n][0]
        if fixed:
            top, y, rect = [], 0, {}
            for li, L in enumerate(tiers):
                for n in L:
                    w, h = self.size[n]
                    rect[n] = (fixed[n], y + 20, fixed[n] + w, y + 20 + h)
                y += max(self.size[n][1] for n in L) + TG
            return rect
        cx = {}
        for L in tiers:
            x = 0
            for i, n in enumerate(L):
                if i:
                    x += W(L[i - 1]) / 2 + self.gap(L[i - 1], n) + W(n) / 2
                cx[n] = x
            mid = x / 2
            for n in L:
                cx[n] -= mid
        tier_of = {n: i for i, L in enumerate(tiers) for n in L}
        for it in range(36):
            seq = range(len(tiers)) if it % 2 == 0 else range(len(tiers) - 1, -1, -1)
            for li in seq:
                L = tiers[li]
                want, wts = [], []
                off, o = [], 0
                for i, n in enumerate(L):
                    if i:
                        o += W(L[i - 1]) / 2 + self.gap(L[i - 1], n) + W(n) / 2
                    off.append(o)
                    a = anchor.get(n)
                    nb = [m for m in self.nbr[n] if tier_of[m] != li]
                    if a and a[1] in cx and tier_of[a[1]] != li:
                        m = a[1]
                        if a[0] == "on":
                            want.append(cx[m])
                        elif a[0] == "left":
                            want.append(cx[m] - W(m) / 2 - W(n) / 2 - 30)
                        elif a[0] == "right":
                            want.append(cx[m] + W(m) / 2 + W(n) / 2 + 30)
                        else:                              # "lane": a free column just left of m
                            want.append(cx[m] - W(m) / 2 - 55)
                        wts.append(5.0)
                    elif nb:
                        xs = sorted(cx[m] for m in nb)
                        k = len(xs)
                        want.append(xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2)
                        wts.append(float(len(nb)))
                    else:
                        want.append(cx[n]), wts.append(0.2)
                res = _isotonic([w - off[i] for i, w in enumerate(want)], wts)
                for i, n in enumerate(L):
                    cx[n] = res[i] + off[i]
        # a microservice drawn on the right moves as a whole next to the one on its left
        for g in sorted(set(self.grp.values()))[1:]:
            shift = None
            for L in tiers:
                mine = [n for n in L if self.grp[n] == g]
                prev = [n for n in L if self.grp[n] < g]
                if mine and prev:
                    room = (min(cx[n] - W(n) / 2 for n in mine)
                            - max(cx[n] + W(n) / 2 for n in prev) - HG_GROUP)
                    shift = room if shift is None else min(shift, room)
            if shift and shift > 0:
                for n in self.names:
                    if self.grp[n] == g:
                        cx[n] -= shift
        # boxes
        top, y = [], 0
        for L in tiers:
            top.append(y)
            y += max(self.size[n][1] for n in L) + TG
        minx = min(cx[n] - W(n) / 2 for n in cx)
        rect = {}
        for li, L in enumerate(tiers):
            for n in L:
                w, h = self.size[n]
                x0 = round(cx[n] - w / 2 - minx + 20)
                rect[n] = (x0, top[li] + 20, x0 + w, top[li] + 20 + h)
        return rect

    # ---------------------------------------------------------- routing
    def candidates(self, rect, e, kmax):
        u, v = e["a"], e["b"]
        U, V = rect[u], rect[v]
        others = [r for n, r in rect.items() if n not in (u, v)]
        umx, umy = (U[0] + U[2]) / 2, (U[1] + U[3]) / 2
        vmx, vmy = (V[0] + V[2]) / 2, (V[1] + V[3]) / 2
        out = []

        def add(pts, base, sides):
            segs = _segs(pts)
            if abs(segs[0][0][0] - segs[0][1][0]) + abs(segs[0][0][1] - segs[0][1][1]) < 16:
                return
            if abs(segs[-1][0][0] - segs[-1][1][0]) + abs(segs[-1][0][1] - segs[-1][1][1]) < 26:
                return
            for p, q in segs:
                if _hits(p, q, U, -0.5) or _hits(p, q, V, -0.5):
                    return
                for r in others:
                    if _hits(p, q, r, MARGIN):
                        return
            out.append({"pts": pts, "cost": base, "ends": sides})
        dx_pen = 0.35
        # straight vertical
        lo, hi = max(U[0], V[0]) + EDGE_IN, min(U[2], V[2]) - EDGE_IN
        if lo <= hi and (V[1] >= U[3] + 30 or V[3] <= U[1] - 30):
            down = V[1] >= U[3]
            xs = set()
            for c in (umx, vmx, (lo + hi) / 2):
                xs.update(_offsets(lo, hi, c, kmax))
            for x in xs:
                pts = [(x, U[3]), (x, V[1])] if down else [(x, U[1]), (x, V[3])]
                add(pts, dx_pen * (abs(x - umx) + abs(x - vmx)),
                    [(u, "b" if down else "t", x), (v, "t" if down else "b", x)])
        # straight horizontal
        lo, hi = max(U[1], V[1]) + EDGE_IN, min(U[3], V[3]) - EDGE_IN
        if lo <= hi and (V[0] >= U[2] + 30 or V[2] <= U[0] - 30):
            right = V[0] >= U[2]
            ys = set()
            for c in (umy, vmy, (lo + hi) / 2, lo + 8):
                ys.update(_offsets(lo, hi, c, kmax))
            for y in ys:
                pts = [(U[2], y), (V[0], y)] if right else [(U[0], y), (V[2], y)]
                add(pts, 0.15 * (abs(y - umy) + abs(y - vmy)),
                    [(u, "r" if right else "l", y), (v, "l" if right else "r", y)])
        # one bend: side of u, then vertical onto v
        yes = _offsets(U[1] + EDGE_IN, U[3] - EDGE_IN, umy, kmax) + _offsets(U[1] + EDGE_IN, U[3] - EDGE_IN, U[3] - 24, 2)
        xts = _offsets(V[0] + EDGE_IN, V[2] - EDGE_IN, vmx, kmax)
        for ye in set(yes):
            for xt in xts:
                if xt >= U[2] + 30:
                    sx, ss = U[2], "r"
                elif xt <= U[0] - 30:
                    sx, ss = U[0], "l"
                else:
                    continue
                if ye <= V[1] - 30:
                    ty, ts = V[1], "t"
                elif ye >= V[3] + 30:
                    ty, ts = V[3], "b"
                else:
                    continue
                add([(sx, ye), (xt, ye), (xt, ty)], 60 + 0.12 * abs(ye - umy) + dx_pen * abs(xt - vmx),
                    [(u, ss, ye), (v, ts, xt)])
        # one bend: bottom / top of u, then horizontal into a side of v (also through the gaps of v's tier)
        xss = _offsets(U[0] + EDGE_IN, U[2] - EDGE_IN, umx, kmax)
        row = sorted(r for r in rect.values() if r[1] == V[1])
        for r1, r2 in zip(row, row[1:]):
            g = (r1[2] + r2[0]) / 2
            if U[0] + EDGE_IN <= g <= U[2] - EDGE_IN and r2[0] - r1[2] >= 2 * MARGIN + 6:
                xss.append(g)
        yts = _offsets(V[1] + EDGE_IN, V[3] - EDGE_IN, vmy, kmax) + _offsets(V[1] + EDGE_IN, V[3] - EDGE_IN, V[1] + 22, 1)
        for xs in xss:
            for yt in set(yts):
                if yt >= U[3] + 30:
                    sy, ss = U[3], "b"
                elif yt <= U[1] - 30:
                    sy, ss = U[1], "t"
                else:
                    continue
                if xs <= V[0] - 26:
                    tx, ts = V[0], "l"
                elif xs >= V[2] + 26:
                    tx, ts = V[2], "r"
                else:
                    continue
                add([(xs, sy), (xs, yt), (tx, yt)], 60 + dx_pen * abs(xs - umx) + 0.12 * abs(yt - vmy),
                    [(u, ss, xs), (v, ts, yt)])
        out.sort(key=lambda c: c["cost"])
        # last resort: two bends through the middle of the gap between the tiers
        if not out:
            if V[1] >= U[3]:
                ym = (U[3] + V[1]) / 2
                for xs in _offsets(U[0] + EDGE_IN, U[2] - EDGE_IN, umx, kmax):
                    for xt in xts:
                        add([(xs, U[3]), (xs, ym), (xt, ym), (xt, V[1])], 3000 + abs(xs - umx) + abs(xt - vmx),
                            [(u, "b", xs), (v, "t", xt)])
            elif V[3] <= U[1]:
                ym = (V[3] + U[1]) / 2
                for xs in _offsets(U[0] + EDGE_IN, U[2] - EDGE_IN, umx, kmax):
                    for xt in xts:
                        add([(xs, U[1]), (xs, ym), (xt, ym), (xt, V[3])], 3000 + abs(xs - umx) + abs(xt - vmx),
                            [(u, "t", xs), (v, "b", xt)])
            out.sort(key=lambda c: c["cost"])
        if not out:
            out.append({"pts": [(umx, umy), (vmx, vmy)], "cost": 20000, "ends": [], "bad": True})
        return out

    @staticmethod
    def conflict(c1, c2):
        """None = not allowed together, else the number of crossings."""
        for (n1, s1, p1) in c1["ends"]:
            for (n2, s2, p2) in c2["ends"]:
                if n1 == n2 and s1 == s2 and abs(p1 - p2) < PORT_SEP:
                    return None
        cross = 0
        for p, q in _segs(c1["pts"]):
            for r, s in _segs(c2["pts"]):
                v1, v2 = p[0] == q[0], r[0] == s[0]
                if v1 == v2:
                    if v1 and abs(p[0] - r[0]) < SEP:
                        a, b = sorted((p[1], q[1]))
                        c, d = sorted((r[1], s[1]))
                        if min(b, d) - max(a, c) > -SEP:
                            return None
                    if not v1 and abs(p[1] - r[1]) < SEP:
                        a, b = sorted((p[0], q[0]))
                        c, d = sorted((r[0], s[0]))
                        if min(b, d) - max(a, c) > -SEP:
                            return None
                    continue
                vp, vq, hr, hs = (p, q, r, s) if v1 else (r, s, p, q)      # vp-vq vertical, hr-hs horizontal
                x = vp[0]
                y = hr[1]
                ya, yb = sorted((vp[1], vq[1]))
                xa, xb = sorted((hr[0], hs[0]))
                inside_v = ya - SEP < y < yb + SEP
                inside_h = xa - SEP < x < xb + SEP
                if inside_v and inside_h:
                    if ya + SEP <= y <= yb - SEP and xa + SEP <= x <= xb - SEP:
                        cross += 1
                    else:
                        return None                            # touching or passing an end too closely
        return cross

    def route(self, rect, kmax, passes=3):
        cands = [self.candidates(rect, e, kmax) for e in self.E]
        n = len(self.E)
        chosen = [None] * n
        order = sorted(range(n), key=lambda i: (len(cands[i]), cands[i][0]["cost"]))
        total = 0
        for it in range(passes):
            changed = False
            for i in order:
                best, bc, bx = None, 1e18, 0
                for c in cands[i]:
                    if c["cost"] >= bc:
                        break
                    x, ok = 0, True
                    for j in range(n):
                        if j == i or chosen[j] is None:
                            continue
                        k = self.conflict(c, chosen[j])
                        if k is None:
                            ok = False
                            break
                        x += k
                    if ok and c["cost"] + CROSS * x < bc:
                        best, bc, bx = c, c["cost"] + CROSS * x, x
                if best is None:                               # nothing fits: keep the cheapest, punish it
                    best, bc = cands[i][0], cands[i][0]["cost"] + 50000
                if best is not chosen[i]:
                    changed = True
                chosen[i] = best
            if not changed and it:
                break

        def total(ch):
            cost = 0
            for i in range(n):
                x = 0
                for j in range(n):
                    if j != i:
                        k = self.conflict(ch[i], ch[j])
                        x += 30000 if k is None else CROSS / 2 * k      # each crossing counted from both sides
                cost += ch[i]["cost"] + x
            return cost

        def best_for(i, ch):
            best, bc = None, 1e18
            for c in cands[i]:
                if c["cost"] >= bc:
                    break
                x, ok = 0, True
                for j in range(n):
                    if j == i or ch[j] is None:
                        continue
                    k = self.conflict(c, ch[j])
                    if k is None:
                        ok = False
                        break
                    x += k
                if ok and c["cost"] + CROSS * x < bc:
                    best, bc = c, c["cost"] + CROSS * x
            return best
        cost = total(chosen)
        return chosen, cost


def class_diagram(d, name, classes, edges, box_fn, iters=None):
    names = list(classes)
    iters = iters or 200 + 45 * len(edges)
    kind = {n: c[0] for n, c in classes.items()}
    lines = {n: box_lines(c[1], c[2]) for n, c in classes.items()}
    size = {n: box_size(n, *lines[n])[:2] for n in classes}
    E = []
    for a, b, k, l in edges:
        http = k == "uses" and kind[a] == "client" and kind[b] in ("controller", "service")
        E.append({"a": a, "b": b, "given": k, "label": l, "http": http, "rel": rel_kind(kind[a], kind[b], k)})
    helpers = raisable(names, kind, E)
    rng = random.Random(name)
    nbr0 = {n: [] for n in names}
    for e in E:
        if not e["http"] and e["a"] != e["b"]:
            nbr0[e["a"]].append(e["b"])
            nbr0[e["b"]].append(e["a"])

    # remote services (reached over HTTP) form a group placed to the right of the caller
    grp, g = {}, 0
    for n in names:
        if n in grp:
            continue
        stack = [n]
        grp[n] = g
        while stack:
            m = stack.pop()
            for o in nbr0[m]:
                if o not in grp:
                    grp[o] = g
                    stack.append(o)
        g += 1
    for e in E:                                            # callee group after caller group
        if e["http"] and grp[e["b"]] <= grp[e["a"]]:
            gb = grp[e["b"]]
            for n in names:
                if grp[n] == gb:
                    grp[n] = max(grp.values()) + 1
    lay = Layout(names, kind, size, E, grp)

    def build_tiers(raised, prev_x=None):
        T = compute_tiers(names, kind, E, raised)
        nt = max(T.values()) + 1
        tiers = [[n for n in names if T[n] == i] for i in range(nt)]
        if prev_x:
            for L in tiers:
                L.sort(key=lambda n: (prev_x.get(n, 0), n))
        else:                                              # barycentre sweeps from the declaration order
            pos = {n: (grp[n], i) for i, n in enumerate(names)}
            for L in tiers:
                L.sort(key=lambda n: pos[n])
            idx = {n: i for L in tiers for i, n in enumerate(L)}
            for sweep in range(8):
                for L in (tiers[1:] if sweep % 2 == 0 else tiers[-2::-1]):
                    def bc(n):
                        nb = [m for m in lay.nbr[n] if T[m] != T[n]]
                        return (grp[n], sum(idx[m] for m in nb) / len(nb) if nb else idx[n])
                    L.sort(key=lambda n: (bc(n), idx[n]))
                    for i, n in enumerate(L):
                        idx[n] = i
        return tiers

    def evaluate(state, kmax=2):
        raised, tiers, anchor = state
        for L in tiers:
            L.sort(key=lambda n: grp[n])                   # stable: the order inside a group is kept
        rect = lay.place(tiers, anchor)
        routes, rc = lay.route(rect, kmax)
        W = max(r[2] for r in rect.values())
        H = max(r[3] for r in rect.values())
        return rc + 0.35 * W + 0.08 * H, rect, routes

    def copy(state):
        raised, tiers, anchor = state
        return dict(raised), [list(L) for L in tiers], dict(anchor)

    def anchor_opts(n, tiers, anchor):
        """None = median of the neighbours; ("on", m) = under / over m; shifted anchors only towards a box of a
        higher tier; never towards a box that is itself anchored to n (two boxes would chase each other)."""
        ti = {m: i for i, L in enumerate(tiers) for m in L}
        free = [m for m in lay.nbr[n] if not (anchor.get(m) and anchor[m][1] == n)]
        up = [m for m in free if ti[m] < ti[n]]
        return [None] + [("on", m) for m in free] + [(k, m) for m in up for k in ("left", "right")] +             [("lane", m) for m in lay.remote[n] if ti[m] < ti[n]]

    def mutate(state):
        raised, tiers, anchor = copy(state)
        r = rng.random()
        if r < 0.15 and helpers:
            h = rng.choice(helpers)
            raised[h] = not raised.get(h)
            rect = lay.place(tiers, anchor)
            px = {n: (rc[0] + rc[2]) / 2 for n, rc in rect.items()}
            # a raised helper goes right next to the box that calls it
            callers = [e["a"] for e in E if e["b"] == h]
            if raised[h] and callers:
                side = rng.choice((-1, 1))
                c = callers[0]
                px[h] = px[c] + side * ((rect[c][2] - rect[c][0]) / 2 + 1)
            tiers = build_tiers(raised, px)
        elif r < 0.6:
            cand = [L for L in tiers if len(L) > 1]
            if cand:
                L = rng.choice(cand)
                i = rng.randrange(len(L))
                j = rng.randrange(len(L))
                if rng.random() < 0.6:
                    j = min(len(L) - 1, max(0, i + rng.choice((-1, 1))))
                n = L.pop(i)
                L.insert(j, n)
        else:
            n = rng.choice(names)
            anchor[n] = rng.choice(anchor_opts(n, tiers, anchor))
        return raised, tiers, anchor

    def anneal(state, n_it, t0):
        cur, cc = state, evaluate(state)[0]
        best = (cur, cc)
        for it in range(n_it):
            temp = t0 * (1 - it / n_it) + 1
            ns = mutate(cur)
            c = evaluate(ns)[0]
            if c <= cc or rng.random() < pow(2.718, -(c - cc) / temp):
                cur, cc = ns, c
                if cc < best[1]:
                    best = (cur, cc)
        return best

    init = {n: ("lane", lay.remote[n][0]) for n in names if lay.remote[n]}
    starts = [({}, None)]
    if helpers:
        starts.append(({h: True for h in helpers}, None))
    if name in HINTS:
        starts.append(({}, HINTS[name]))
    best = None
    for st, hint in starts:
        tiers = build_tiers(st)
        anchor = dict(init)
        if hint:
            rank = {n: i for i, n in enumerate(hint["order"])}
            for L in tiers:
                L.sort(key=lambda n: rank.get(n, 99))
            anchor.update(hint["anchor"])
            b = (st, tiers, anchor)
            b = min((b, evaluate(b)[0]), anneal(b, iters // len(starts), 60), key=lambda t: t[1])
        else:
            b = anneal((st, tiers, anchor), iters // len(starts), 400)
        if best is None or b[1] < best[1]:
            best = b
    best = anneal(best[0], iters // 2, 150)
    extra = 0
    while best[1] >= 0.9 * CROSS and extra < 4:          # a crossing or an arrow with two bends left: search on
        best = min(best, anneal(best[0], iters, 2500), key=lambda b: b[1])
        extra += 1
    best = min(best, anneal(best[0], iters // 2, 40), key=lambda b: b[1])
    # final polish: try every anchor of every box and every neighbour swap, keep what helps
    cur, cc = best
    for rnd in range(3):
        improved = False
        for n in names:
            for o in anchor_opts(n, cur[1], cur[2]):
                if o == cur[2].get(n):
                    continue
                ns = copy(cur)
                ns[2][n] = o
                c = evaluate(ns)[0]
                if c < cc - 0.5:
                    cur, cc, improved = ns, c, True
        for ti in range(len(cur[1])):
            for i in range(len(cur[1][ti]) - 1):
                ns = copy(cur)
                L = ns[1][ti]
                L[i], L[i + 1] = L[i + 1], L[i]
                c = evaluate(ns)[0]
                if c < cc - 0.5:
                    cur, cc, improved = ns, c, True
        if not improved:
            break
    best = (cur, cc)
    cost, rect, routes = evaluate(best[0], kmax=5)
    hint = HINTS.get(name, {})
    if "x" in hint:                                        # a hand-made layout, kept when it is cheaper
        st = best[0]
        rank = {n: i for i, n in enumerate(hint["order"])}
        tiers = build_tiers({})
        for L in tiers:
            L.sort(key=lambda n: (grp[n], rank.get(n, 99)))
        r2 = lay.place(tiers, {}, fixed=hint["x"])
        ro2, rc2 = lay.route(r2, 5)
        c2 = rc2 + 0.35 * max(r[2] for r in r2.values()) + 0.08 * max(r[3] for r in r2.values())
        if c2 < cost:
            cost, rect, routes = c2, r2, ro2
    if __import__("os").environ.get("CLS_DEBUG"):
        print("   tiers", best[0][1]); print("   anchors", best[0][2]); print("   raised", best[0][0])
        for n in names: print("   ", n, rect[n])

    # ---------------------------------------------------------- draw
    ids = {}
    for n in names:
        x0, y0, x1, y1 = rect[n]
        ids[n] = box_fn(d, n, kind[n], lines[n][0], lines[n][1], x0, y0, x1 - x0)
    bad = 0
    for e, r in zip(E, routes):
        a, b = e["a"], e["b"]
        pts = r["pts"]
        bad += len(pts) > 3 or bool(r.get("bad"))
        ax, ay, ax1, ay1 = rect[a]
        bx, by, bx1, by1 = rect[b]
        (sx, sy), (tx, ty) = pts[0], pts[-1]
        rel = "link" if e["given"] == "assoc" else e["rel"]
        st = STYLE[rel] + (f"exitX={(sx - ax) / (ax1 - ax):.4f};exitY={(sy - ay) / (ay1 - ay):.4f};exitDx=0;exitDy=0;"
                           f"exitPerimeter=0;entryX={(tx - bx) / (bx1 - bx):.4f};entryY={(ty - by) / (by1 - by):.4f};"
                           f"entryDx=0;entryDy=0;entryPerimeter=0;")
        eid = d.e(ids[a], ids[b], st, "", pts=pts[1:-1])
        if e["given"] == "assoc" and " .. " in e["label"]:
            horiz = pts[0][1] == pts[1][1]
            for txt, pos_ in zip(e["label"].split(" .. "), (-0.8, 0.8)):
                off = '<mxPoint y="-10" as="offset"/>' if horiz else '<mxPoint x="10" as="offset"/>'
                d.cells.append(
                    f'<mxCell id="{d.nid()}" value="{esc(txt.strip())}" style="edgeLabel;html=1;resizable=0;'
                    f'labelBackgroundColor=none;fontSize=11;" vertex="1" connectable="0" parent="{eid}">'
                    f'<mxGeometry x="{pos_}" relative="1" as="geometry">{off}</mxGeometry></mxCell>')
    crossings = sum(Layout.conflict(routes[i], routes[j]) or 0 for i in range(len(E)) for j in range(i + 1, len(E)))
    for i in range(len(E)):
        for j in range(i + 1, len(E)):
            if Layout.conflict(routes[i], routes[j]) is None:
                print(f"  ! arrows too close: {E[i]['a']}->{E[i]['b']} / {E[j]['a']}->{E[j]['b']}")
    print(f"{name}: cost {cost:.0f}, bends>1: {bad}, crossings: {crossings}, "
          f"size {max(r[2] for r in rect.values()):.0f}x{max(r[3] for r in rect.values()):.0f}")
    return rect
