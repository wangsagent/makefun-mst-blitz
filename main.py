import os
from _json import make_scanner


# The standard library's C JSON scanner, used directly to avoid importing
# the whole json package. It needs a context object with these attributes;
# parse_int=int keeps every weight exact, however many digits it has.
class _ScannerContext:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = None
    strict = True
    memo = {}


try:
    _scan = make_scanner(_ScannerContext)
except Exception:
    _scan = None
_SEPARATORS = bytes.maketrans(b" \n", b",,")


def solve():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    name = os.listdir(inp)[0]
    with open(inp + "/" + name, "rb") as f:
        data = f.read()

    # The input is plain decimal integers separated by single spaces and
    # newlines, ending with a newline. Translating the separators to
    # commas and wrapping the text in brackets makes it a JSON array,
    # which the C scanner parses into a flat list of ints far faster than
    # splitting and converting token by token.
    try:
        if _scan is not None and data.endswith(b"\n"):
            nums = _scan("[" + data[:-1].translate(_SEPARATORS).decode() + "]", 0)[0]
        else:
            nums = list(map(int, data.split()))
    except Exception:
        nums = list(map(int, data.split()))

    n, m = nums[0], nums[1]
    need = n - 1
    total = 0
    taken = 0

    if need > 0:
        us = nums[2::3]
        vs = nums[3::3]
        ws = nums[4::3]
        # Union-find with the component size stored negated at the root:
        # parent[x] < 0 marks a root, and -parent[x] is its size.
        parent = [-1] * n

        # Two orderings, picked by the shape of the input. When the graph
        # is dense, or a sample of the weights shows heavy repetition
        # (many equal weights make packed-integer sorting slow), sorting
        # edge indices by weight wins. Otherwise each edge is packed into
        # one integer -- weight in the high bits, then the two endpoints,
        # each below 50000 < 2**16 -- and sorting those integers sorts by
        # weight with the endpoints riding along.
        if m > 10 * n or len(set(ws[::max(1, m // 512)])) < 256:
            order = sorted(range(m), key=ws.__getitem__)
            for i in order:
                u = us[i]
                v = vs[i]
                while parent[u] >= 0:
                    pu = parent[u]
                    if parent[pu] < 0:
                        u = pu
                        break
                    parent[u] = parent[pu]
                    u = parent[u]
                while parent[v] >= 0:
                    pv = parent[v]
                    if parent[pv] < 0:
                        v = pv
                        break
                    parent[v] = parent[pv]
                    v = parent[v]
                if u != v:
                    if parent[u] > parent[v]:
                        u, v = v, u
                    parent[u] += parent[v]
                    parent[v] = u
                    total += ws[i]
                    taken += 1
                    if taken == need:
                        break
        else:
            edges = [(w << 32) + (u << 16) + v for u, v, w in zip(us, vs, ws)]
            edges.sort()
            for e in edges:
                u = (e >> 16) & 65535
                v = e & 65535
                while parent[u] >= 0:
                    pu = parent[u]
                    if parent[pu] < 0:
                        u = pu
                        break
                    parent[u] = parent[pu]
                    u = parent[u]
                while parent[v] >= 0:
                    pv = parent[v]
                    if parent[pv] < 0:
                        v = pv
                        break
                    parent[v] = parent[pv]
                    v = parent[v]
                if u != v:
                    if parent[u] > parent[v]:
                        u, v = v, u
                    parent[u] += parent[v]
                    parent[v] = u
                    total += e >> 32
                    taken += 1
                    if taken == need:
                        break

    answer = total if taken == need else -1
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    with open(out + "/" + name.rsplit(".", 1)[0] + ".out", "w") as f:
        f.write(str(answer) + "\n")


solve()
