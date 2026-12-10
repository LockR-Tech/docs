"""Layered UML class diagrams (Sugiyama style) for the SDD detailed design.

* layers from the dependencies: controllers / scheduled components on top, then services, then clients /
  repositories / helper components, entities at the bottom; a layer that is too wide is split in two;
* order inside a layer by barycentre sweeps, x positions by isotonic regression towards the connected boxes,
  so that most arrows are straight vertical lines from the middle of one box to the middle of the next;
* every arrow leaves the bottom side and enters the top side; several arrows on one side are spread evenly
  around the middle; each horizontal jog has its own lane in the gap between two layers (lanes ordered to
  minimise crossings), long edges run through reserved slots between the boxes, so arrows never overlap and
  never cross a box;
* UML notation: directed association (solid line, open arrow) for a reference held in a field (injected
  controller -> service, service -> repository / client / component ...), dependency (dashed line, open
  arrow) for a type that is only used (repository -> entity, Feign client -> remote controller, events),
  realization (dashed line, hollow triangle), generalization (solid line, hollow triangle); no labels;
* long method signatures are wrapped after a parameter, continuation lines indented."""
import re

try:
    from PIL import ImageFont
    _F11, _F12B = ImageFont.truetype("arial.ttf", 11), ImageFont.truetype("arialbd.ttf", 12)

    def text_w(s, bold=False):
        return (_F12B if bold else _F11).getlength(s)
except Exception:                                   # pragma: no cover
    def text_w(s, bold=False):
        return len(s) * (7.2 if bold else 6.1)

HEAD = 40               # stereotype + name
LINE = 13.2             # html text, fontSize 11
MAX_TEXT = 330          # widest text line in a box before wrapping
HG, DG = 36, 18         # horizontal gap box-box, box-dummy / dummy-dummy
MAX_LAYER_W = 1900
LANE = 11               # distance between two horizontal lanes
GAP_MIN = 46
INDENT = " " * 6

STEREO = {"controller": "Controller", "service": "Service", "interface": "Interface", "repository": "Repository",
          "entity": "Entity", "client": "FeignClient", "external": "External", "component": "Component", "dto": "DTO"}
KIND_RANK = {"controller": 0, "component": 1, "service": 1, "interface": 2, "client": 2, "repository": 2,
             "external": 2, "dto": 3, "entity": 3}
WRAPPERS = ("ApiResponse", "ResponseEntity")

_E = "edgeStyle=none;rounded=0;html=1;strokeColor=#000000;"
STYLE = {
    "association": _E + "endArrow=open;endSize=10;",
    "dependency": _E + "dashed=1;endArrow=open;endSize=10;",
    "realization": _E + "dashed=1;endArrow=block;endFill=0;endSize=12;",
    "generalization": _E + "endArrow=block;endFill=0;endSize=12;",
    "link": _E + "endArrow=none;",
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def strip_wrappers(sig):
    for w in WRAPPERS:
        while True:
            i = sig.find(w + "<")
            if i < 0:
                break
            j, depth = i + len(w) + 1, 1
            k = j
            while depth and k < len(sig):
                depth += {"<": 1, ">": -1}.get(sig[k], 0)
                k += 1
            inner = sig[j:k - 1]
            sig = sig[:i] + ("void" if inner in ("Void", "?") else inner) + sig[k:]
        sig = re.sub(r"\b%s\b" % w, "void", sig)
    return sig


def wrap(line, limit=MAX_TEXT):
    """Break a signature after ', ' / '(' so that no line is wider than `limit`."""
    if text_w(line) <= limit:
        return [line]
    parts, cur, depth = [], "", 0          # break points only outside <...> (generic arguments stay together)
    for i, ch in enumerate(line):
        cur += ch
        depth += {"<": 1, ">": -1}.get(ch, 0)
        if depth == 0 and (ch == "(" or (ch == " " and line[i - 1] == ",")):
            parts.append(cur)
            cur = ""
    parts.append(cur)
    out, cur = [], ""
    for p in parts:
        cand = cur + p
        if cur and text_w(cand if not out else INDENT + cand) > limit:
            out.append(cur.rstrip())
            cur = p
        else:
            cur = cand
    out.append(cur.rstrip())
    return [out[0]] + [INDENT + s for s in out[1:]]


def box_lines(attrs, methods):
    la = [l for a in attrs for l in wrap(strip_wrappers(a))]
    lm = [l for m in methods for l in wrap(strip_wrappers(m))]
    return la, lm


def box_size(name, la, lm):
    w = max(150, text_w(name, True) + 30, *(text_w(s) + 22 for s in la + lm))
    ha = round(len(la) * LINE) + 8 if la else 10
    hm = round(len(lm) * LINE) + 8 if lm else 10
    return float(int(w + 0.999)), HEAD + ha + 8 + hm, ha, hm


def rel_kind(ka, kb, given):
    if given == "impl":
        return "realization"
    if given == "ext":
        return "generalization"
    if given == "assoc":
        return "link"
    if given == "async" or ka == "client" or kb in ("entity", "dto", "external"):
        return "dependency"
    return "association"


def _isotonic(want, wts):
    """Weighted isotonic regression (non-decreasing) - pool adjacent violators."""
    blocks = []                                   # [value, weight, count]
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


def class_diagram(d, name, classes, edges, box_fn):
    """classes: name -> (kind, attrs, methods); edges: (a, b, kind, label). box_fn draws a box and returns its id."""
    kind = {n: c[0] for n, c in classes.items()}
    lines = {n: box_lines(c[1], c[2]) for n, c in classes.items()}
    size = {n: box_size(n, *lines[n])[:2] for n in classes}

    # ------------------------------------------------------------ layers
    same_layer = [(a, b, k, l) for a, b, k, l in edges if k == "assoc" and kind[a] == kind[b] == "entity"]
    down = [(a, b) for a, b, k, l in edges if (a, b, k, l) not in same_layer and a != b]
    succ = {n: [] for n in classes}
    for a, b in down:
        succ[a].append(b)
    # break cycles (DFS back edges are reversed for the layering)
    state, back = {}, set()

    def dfs(u):
        state[u] = 1
        for v in succ[u]:
            if state.get(v) == 1:
                back.add((u, v))
            elif v not in state:
                dfs(v)
        state[u] = 2
    for n in sorted(classes, key=lambda n: KIND_RANK[kind[n]]):
        if n not in state:
            dfs(n)
    dag = [(b, a) if (a, b) in back else (a, b) for a, b in down]
    layer = {}
    preds = {n: [a for a, b in dag if b == n] for n in classes}

    def lp(n, seen=()):
        if n not in layer:
            ps = preds[n]
            layer[n] = max((lp(p) + 1 for p in ps), default=KIND_RANK[kind[n]] if not ps and not any(
                a == n for a, b in dag) else 0)
        return layer[n]
    for n in classes:
        lp(n)
    # isolated boxes and sources: never below their natural tier; entities all in the last layer
    for n in classes:
        if kind[n] != "entity" and not any(b == n for a, b in dag) and any(a == n for a, b in dag):
            layer[n] = 0
    nonent = [layer[n] for n in classes if kind[n] != "entity"]
    if any(kind[n] == "entity" for n in classes):
        bottom = (max(nonent) + 1) if nonent else 0
        for n in classes:
            if kind[n] == "entity":
                layer[n] = max(bottom, layer[n])
        bottom = max(layer[n] for n in classes if kind[n] == "entity")
        for n in classes:
            if kind[n] == "entity":
                layer[n] = bottom
    # pull a box down next to its targets when nothing forces it up (keeps edges short)
    for _ in range(3):
        for n in sorted(classes, key=lambda n: -layer[n]):
            outs = [b for a, b in dag if a == n]
            if outs and kind[n] != "entity" and any(b == n for a, b in dag):
                layer[n] = max(layer[n], min(layer[b] for b in outs) - 1)
    nl = max(layer.values()) + 1
    layers = [[n for n in classes if layer[n] == L] for L in range(nl)]
    layers = [L for L in layers if L]
    layer = {n: i for i, L in enumerate(layers) for n in L}

    # split layers that are too wide (initial order: kind, then name)
    def width(ns):
        return sum(size[n][0] for n in ns) + HG * (len(ns) - 1)
    out = []
    for L in layers:
        L = sorted(L, key=lambda n: (KIND_RANK[kind[n]], n))
        if width(L) <= MAX_LAYER_W or len(L) < 2:
            out.append(L)
            continue
        # sinks (no outgoing edge) go to the second row, the others stay; fall back to a plain split
        first = [n for n in L if any(a == n for a, b in dag)]
        second = [n for n in L if n not in first]
        if not first or not second or width(first) > MAX_LAYER_W or width(second) > MAX_LAYER_W:
            first, cur = [], 0
            for n in L:
                if first and cur + HG + size[n][0] > MAX_LAYER_W:
                    break
                first.append(n)
                cur += (HG if len(first) > 1 else 0) + size[n][0]
            second = [n for n in L if n not in first]
        out += [first, second]
    layers = out
    layer = {n: i for i, L in enumerate(layers) for n in L}
    # an edge between two boxes of one split layer would be horizontal: push its target one layer lower
    changed = True
    while changed:
        changed = False
        for a, b in dag:
            if layer[b] <= layer[a]:
                layers[layer[b]].remove(b)
                if layer[a] + 1 >= len(layers):
                    layers.append([])
                layers[layer[a] + 1].append(b)
                layer = {n: i for i, L in enumerate(layers) for n in L}
                changed = True
    layers = [L for L in layers if L]
    layer = {n: i for i, L in enumerate(layers) for n in L}

    # ------------------------------------------------------------ dummy nodes for long edges
    chains = []                                   # (orig a, orig b, rel, label, [nodes from top to bottom], reversed)
    dummies = {}
    for a, b, k, l in edges:
        if (a, b, k, l) in same_layer:
            continue
        rev = (a, b) in back
        top, bot = (b, a) if rev else (a, b)
        path = [top]
        for L in range(layer[top] + 1, layer[bot]):
            dn = f"__d{len(dummies)}"
            dummies[dn] = L
            layers[L].append(dn)
            path.append(dn)
        path.append(bot)
        chains.append((a, b, rel_kind(kind[a], kind[b], k), l, path, rev))
    isdummy = lambda n: n in dummies
    W = lambda n: 0 if isdummy(n) else size[n][0]
    up = {n: [] for L in layers for n in L}
    dn_ = {n: [] for L in layers for n in L}
    for *_, path, _r in chains:
        for u, v in zip(path, path[1:]):
            dn_[u].append(v)
            up[v].append(u)

    # ------------------------------------------------------------ order (barycentre sweeps)
    pos = {n: i for L in layers for i, n in enumerate(L)}

    def sweep(Ls, nbr):
        for L in Ls:
            bc = {}
            for n in L:
                ns = nbr[n]
                bc[n] = sum(pos[m] for m in ns) / len(ns) if ns else pos[n]
            L.sort(key=lambda n: (bc[n], pos[n]))
            for i, n in enumerate(L):
                pos[n] = i
    for it in range(10):
        sweep(layers[1:], up)
        sweep(layers[-2::-1], dn_)
    # keep chains that share a pair of layers in a consistent order
    # ------------------------------------------------------------ x positions
    def gap(u, v):
        return HG if not isdummy(u) and not isdummy(v) else DG
    cx = {}
    for L in layers:
        x = 0
        for i, n in enumerate(L):
            if i:
                x += gap(L[i - 1], n) + W(L[i - 1]) / 2
            x += W(n) / 2 if i else W(n) / 2
            cx[n] = x
    for L in layers:                               # centre every layer
        mid = (cx[L[0]] - W(L[0]) / 2 + cx[L[-1]] + W(L[-1]) / 2) / 2
        for n in L:
            cx[n] -= mid

    def place(L, want, wts):
        off, o = [], 0
        for i, n in enumerate(L):
            if i:
                o += W(L[i - 1]) / 2 + gap(L[i - 1], n) + W(n) / 2
            off.append(o)
        res = _isotonic([want[n] - off[i] for i, n in enumerate(L)], [wts[n] for n in L])
        for i, n in enumerate(L):
            cx[n] = res[i] + off[i]
    for it in range(24):
        order = list(range(len(layers))) if it % 2 == 0 else list(range(len(layers)))[::-1]
        for li in order:
            L = layers[li]
            want, wts = {}, {}
            for n in L:
                ns = up[n] + dn_[n]
                if ns:
                    xs = sorted(cx[m] for m in ns)
                    m = len(xs)
                    want[n] = xs[m // 2] if m % 2 else (xs[m // 2 - 1] + xs[m // 2]) / 2
                    wts[n] = (4.0 if isdummy(n) else 1.0) * len(ns)
                else:
                    want[n], wts[n] = cx[n], 0.2
            place(L, want, wts)

    # ------------------------------------------------------------ straighten: a box joined to a single box
    # (one edge on that side) moves onto the axis of that box when the row leaves room for it
    def room(L, i):
        n = L[i]
        lo = -1e9 if i == 0 else cx[L[i - 1]] + W(L[i - 1]) / 2 + gap(L[i - 1], n) + W(n) / 2
        hi = 1e9 if i == len(L) - 1 else cx[L[i + 1]] - W(L[i + 1]) / 2 - gap(n, L[i + 1]) - W(n) / 2
        return lo, hi
    for it in range(6):
        for li in (range(len(layers)) if it % 2 else range(len(layers) - 1, -1, -1)):
            L = layers[li]
            for i, n in enumerate(L):
                if isdummy(n):
                    continue
                for nbrs in (up[n], dn_[n]):
                    if len(nbrs) != 1:
                        continue
                    m = nbrs[0]
                    if not isdummy(m) and len(up[m] + dn_[m]) > 1 and len(up[n] + dn_[n]) > 1:
                        continue          # both boxes have other edges: keep the barycentre position
                    lo, hi = room(L, i)
                    cx[n] = min(max(cx[m], lo), hi)
                    break

    # ------------------------------------------------------------ ports
    # pieces of chains between two consecutive layers
    pieces = []                                    # dict(top, bot, gap index, chain index)
    for ci, (*_, path, _r) in enumerate(chains):
        for u, v in zip(path, path[1:]):
            pieces.append({"u": u, "v": v, "g": layer[u] if not isdummy(u) else dummies[u], "c": ci})
    for p in pieces:
        p["g"] = layer[p["u"]] if p["u"] in layer else dummies[p["u"]]

    def spread(n, items, key):
        if isdummy(n):
            for it in items:
                yield it, cx[n]
            return
        k = len(items)
        w = size[n][0]
        step = min(26.0, (w - 24) / max(k, 1))
        items = sorted(items, key=key)
        for i, it in enumerate(items):
            yield it, cx[n] + (i - (k - 1) / 2) * step
    for n in up:
        outs = [p for p in pieces if p["u"] == n]
        for p, x in spread(n, outs, lambda p: cx[p["v"]]):
            p["xt"] = x
        ins = [p for p in pieces if p["v"] == n]
        for p, x in spread(n, ins, lambda p: cx[p["u"]]):
            p["xb"] = x
    # snap almost-straight pieces: move the port of a side that carries only this edge, if it stays on the box
    nports = {}
    for p in pieces:
        nports[(p["u"], "b")] = nports.get((p["u"], "b"), 0) + 1
        nports[(p["v"], "t")] = nports.get((p["v"], "t"), 0) + 1

    def on_box(n, x):
        return isdummy(n) and abs(x - cx[n]) < 0.5 or (not isdummy(n) and abs(x - cx[n]) <= W(n) / 2 - 14)
    for p in pieces:
        dx = abs(p["xt"] - p["xb"])
        if 0 < dx < 40:
            if nports[(p["v"], "t")] == 1 and not isdummy(p["v"]) and on_box(p["v"], p["xt"]):
                p["xb"] = p["xt"]
            elif nports[(p["u"], "b")] == 1 and not isdummy(p["u"]) and on_box(p["u"], p["xb"]):
                p["xt"] = p["xb"]
        if abs(p["xt"] - p["xb"]) < 1.5:
            p["xb"] = p["xt"]
    # a dummy carries one vertical line: make both pieces at its x
    # vertical parts of two pieces in one gap must keep 12 px apart: nudge a box port (not a dummy)
    SEP = 12
    for it in range(8):
        moved = False
        byg = {}
        for p in pieces:
            byg.setdefault(p["g"], []).append(p)
        for ps in byg.values():
            ends = []                              # (x, piece, which)
            for p in ps:
                ends.append((p["xt"], p, "xt"))
                if p["xb"] != p["xt"]:
                    ends.append((p["xb"], p, "xb"))
            for i in range(len(ends)):
                for j in range(i + 1, len(ends)):
                    (x1, p1, k1), (x2, p2, k2) = ends[i], ends[j]
                    if p1 is p2 or abs(x1 - x2) >= SEP:
                        continue
                    for p, k, other in ((p2, k2, x1), (p1, k1, x2)):
                        n = p["u"] if k == "xt" else p["v"]
                        if isdummy(n):
                            continue
                        x = p[k]
                        nx = other + SEP if x >= other else other - SEP
                        if on_box(n, nx):
                            if p["xt"] == p["xb"]:
                                p["xt"] = p["xb"] = nx if on_box(p["u"], nx) and on_box(p["v"], nx) else p[k]
                                if p["xt"] != nx:
                                    p[k] = nx
                            else:
                                p[k] = nx
                            moved = True
                            break
        if not moved:
            break

    # ------------------------------------------------------------ lanes per gap
    gaps = {}
    for p in pieces:
        gaps.setdefault(p["g"], []).append(p)

    def cost_above(i, j):                          # crossings when i's lane is above j's lane
        Ii = (min(i["xt"], i["xb"]), max(i["xt"], i["xb"]))
        Ij = (min(j["xt"], j["xb"]), max(j["xt"], j["xb"]))
        inside = lambda x, I: I[0] + 0.5 < x < I[1] - 0.5
        return int(inside(j["xt"], Ii)) + int(inside(i["xb"], Ij))
    lanes = {}
    for g, ps in gaps.items():
        bent = [p for p in ps if p["xt"] != p["xb"]]
        order = []
        rest = list(bent)
        while rest:
            best = min(rest, key=lambda i: (sum(cost_above(i, j) for j in rest if j is not i),
                                             -abs(i["xt"] - i["xb"])))
            order.append(best)
            rest.remove(best)
        # share a lane when the horizontal intervals do not overlap and the order is kept
        lane_of, lane_iv = [], []
        for p in order:
            I = (min(p["xt"], p["xb"]) - 8, max(p["xt"], p["xb"]) + 8)
            li = len(lane_iv)
            for k in range(len(lane_iv) - 1, -1, -1):
                if any(not (I[1] < J[0] or J[1] < I[0]) for J in lane_iv[k]):
                    break
                li = k
            if li == len(lane_iv):
                lane_iv.append([])
            # never put a piece above one that was ordered before it
            li = max([li] + [lane_of[q] for q in range(len(order[:len(lane_of)]))])
            if li == len(lane_iv):
                lane_iv.append([])
            lane_iv[li].append(I)
            lane_of.append(li)
            p["lane"] = li
        lanes[g] = len(lane_iv)

    # ------------------------------------------------------------ y positions
    top, y = [], 20
    for li, L in enumerate(layers):
        top.append(y)
        hmax = max((size[n][1] for n in L if not isdummy(n)), default=0)
        n_l = lanes.get(li, 0)
        y += hmax + max(GAP_MIN, 2 * 20 + n_l * LANE)
    bottom_of = {}
    for li, L in enumerate(layers):
        bottom_of[li] = top[li] + max((size[n][1] for n in L if not isdummy(n)), default=0)
    minx = min(cx[n] - W(n) / 2 for L in layers for n in L)
    X = lambda x: x - minx + 20

    geo, ids = {}, {}
    for li, L in enumerate(layers):
        for n in L:
            if isdummy(n):
                continue
            w, h = size[n]
            x0 = X(cx[n] - w / 2)
            ids[n] = box_fn(d, n, kind[n], lines[n][0], lines[n][1], x0, top[li], w)
            geo[n] = (x0, top[li], w, h)

    def lane_y(g, k):
        y0 = bottom_of[g] + 20
        span = (top[g + 1] - 20) - y0
        n_l = lanes[g]
        return y0 + (span / 2 if n_l == 1 else span * k / max(n_l - 1, 1)) if n_l else y0

    # ------------------------------------------------------------ edges
    for ci, (a, b, rel, label, path, rev) in enumerate(chains):
        ps = [p for p in pieces if p["c"] == ci]
        pts = []
        u0 = path[0]
        pts.append((X(ps[0]["xt"]), geo[u0][1] + geo[u0][3]))
        for p in ps:
            if p["xt"] != p["xb"]:
                yl = lane_y(p["g"], p["lane"])
                pts += [(X(p["xt"]), yl), (X(p["xb"]), yl)]
        vlast = path[-1]
        pts.append((X(ps[-1]["xb"]), geo[vlast][1]))
        if rev:
            pts = pts[::-1]
        src, tgt = (a, b)
        (sx, sy), (tx, ty) = pts[0], pts[-1]
        ax, ay, aw, ah = geo[src]
        bx, by, bw, bh = geo[tgt]
        st = STYLE[rel] + (f"exitX={(sx - ax) / aw:.4f};exitY={(sy - ay) / ah:.4f};exitDx=0;exitDy=0;exitPerimeter=0;"
                           f"entryX={(tx - bx) / bw:.4f};entryY={(ty - by) / bh:.4f};entryDx=0;entryDy=0;entryPerimeter=0;")
        d.e(ids[src], ids[tgt], st, "", pts=pts[1:-1])
    # entity - entity association in the bottom layer: under the boxes, multiplicities at both ends
    yb = max(g[1] + g[3] for g in geo.values()) + 24
    for k, (a, b, kd, label) in enumerate(same_layer):
        ax, ay, aw, ah = geo[a]
        bx, by, bw, bh = geo[b]
        xa, xb = ax + aw / 2 + 30, bx + bw / 2 - 30
        yl = yb + k * LANE
        st = STYLE["link"] + (f"exitX={(xa - ax) / aw:.4f};exitY=1;exitDx=0;exitDy=0;exitPerimeter=0;"
                              f"entryX={(xb - bx) / bw:.4f};entryY=1;entryDx=0;entryDy=0;entryPerimeter=0;")
        eid = d.e(ids[a], ids[b], st, "", pts=[(xa, yl), (xb, yl)])
        if " .. " in label:
            for txt, pos_ in zip(label.split(" .. "), (-0.85, 0.85)):
                d.cells.append(
                    f'<mxCell id="{d.nid()}" value="{esc(txt.strip())}" style="edgeLabel;html=1;resizable=0;'
                    f'labelBackgroundColor=#ffffff;fontSize=11;" vertex="1" connectable="0" parent="{eid}">'
                    f'<mxGeometry x="{pos_}" relative="1" as="geometry"><mxPoint x="12" as="offset"/></mxGeometry></mxCell>')
    return geo
