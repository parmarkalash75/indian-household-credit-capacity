"""
Weighted k-prototypes clustering in plain numpy (no extra packages needed).

k-prototypes (Huang 1997/1998) = k-means for number columns + k-modes for category columns.
Distance from a household to a segment centre:
    sum over number columns of (x - centre)^2            (columns standardised first)
  + gamma x number of category columns that do not match the centre's category
Each segment's centre = weighted average of its number columns + weighted most-common category.
Survey weights enter in the centre updates, the starting points and the cost, so a household that
stands for 2,000 real households counts 2,000 times. Lloyd-style batch updates; several random
starts (k-means++ style), keep the start with the lowest weighted cost.
"""
import numpy as np


def wstandardise(X, w):
    m = (X * w[:, None]).sum(0) / w.sum()
    s = np.sqrt(((X - m) ** 2 * w[:, None]).sum(0) / w.sum())
    return (X - m) / s, m, s


def distances(Xn, Xc, Cn, Cc, gamma):
    d = np.empty((len(Xn), len(Cn)))
    for j in range(len(Cn)):
        d[:, j] = ((Xn - Cn[j]) ** 2).sum(1) + gamma * (Xc != Cc[j]).sum(1)
    return d


def _init(Xn, Xc, w, k, gamma, rng):
    """k-means++ seeding with the mixed distance; picks are weighted by survey weight."""
    p = w / w.sum()
    idx = [rng.choice(len(w), p=p)]
    dmin = distances(Xn, Xc, Xn[idx], Xc[idx], gamma)[:, 0]
    for _ in range(1, k):
        q = w * dmin
        i = rng.choice(len(w), p=q / q.sum())
        idx.append(i)
        dmin = np.minimum(dmin, distances(Xn, Xc, Xn[[i]], Xc[[i]], gamma)[:, 0])
    return Xn[idx].copy(), Xc[idx].copy()


def _update(Xn, Xc, w, lab, k, ncat):
    Cn = np.zeros((k, Xn.shape[1])); Cc = np.zeros((k, Xc.shape[1]), dtype=Xc.dtype)
    for j in range(k):
        m = lab == j
        wj = w[m]
        Cn[j] = (Xn[m] * wj[:, None]).sum(0) / wj.sum()
        for c in range(Xc.shape[1]):
            Cc[j, c] = np.argmax(np.bincount(Xc[m, c], weights=wj, minlength=ncat[c]))
    return Cn, Cc


def fit_once(Xn, Xc, w, k, gamma, rng, max_iter=100, init=None):
    ncat = Xc.max(0) + 1
    Cn, Cc = init if init is not None else _init(Xn, Xc, w, k, gamma, rng)
    lab = None
    for it in range(1, max_iter + 1):
        d = distances(Xn, Xc, Cn, Cc, gamma)
        new = d.argmin(1)
        # an empty segment gets the household that is currently worst served
        for j in range(k):
            if not (new == j).any():
                far = d[np.arange(len(new)), new].argmax(); new[far] = j
        if lab is not None and (new == lab).all():
            break
        lab = new
        Cn, Cc = _update(Xn, Xc, w, lab, k, ncat)
    d = distances(Xn, Xc, Cn, Cc, gamma)
    cost = (w * d[np.arange(len(lab)), lab]).sum()
    return dict(labels=lab, Cn=Cn, Cc=Cc, cost=cost, n_iter=it)


def fit(Xn, Xc, w, k, gamma, n_init=10, seed=0, max_iter=100):
    rng = np.random.default_rng(seed)
    best = None
    for r in range(n_init):
        res = fit_once(Xn, Xc, w, k, gamma, rng, max_iter)
        if best is None or res["cost"] < best["cost"]:
            best = res
    return best


def assign(Xn, Xc, Cn, Cc, gamma):
    return distances(Xn, Xc, Cn, Cc, gamma).argmin(1)


def adjusted_rand(a, b, w=None):
    """Adjusted Rand index (Hubert and Arabie 1985); with w, uses weighted counts."""
    w = np.ones(len(a)) if w is None else w
    _, ai = np.unique(a, return_inverse=True); _, bi = np.unique(b, return_inverse=True)
    M = np.zeros((ai.max() + 1, bi.max() + 1)); np.add.at(M, (ai, bi), w)
    c2 = lambda x: x * (x - 1) / 2
    n = M.sum(); sij = c2(M).sum(); sa = c2(M.sum(1)).sum(); sb = c2(M.sum(0)).sum()
    exp = sa * sb / c2(n)
    return (sij - exp) / ((sa + sb) / 2 - exp)


def silhouette(Xn, Xc, lab, gamma):
    """Average silhouette on a (small) sample using the k-prototypes distance (not squared-root)."""
    n = len(lab)
    D = np.empty((n, n))
    for i in range(0, n, 500):
        D[i:i+500] = ((Xn[i:i+500, None, :] - Xn[None]) ** 2).sum(-1) + gamma * (Xc[i:i+500, None, :] != Xc[None]).sum(-1)
    ks = np.unique(lab)
    cnt = np.array([(lab == j).sum() for j in ks])
    own = np.searchsorted(ks, lab)
    sums = np.stack([D[:, lab == j].sum(1) for j in ks], 1)
    a = sums[np.arange(n), own] / np.maximum(cnt[own] - 1, 1)
    other = sums / cnt
    other[np.arange(n), own] = np.inf
    b = other.min(1)
    s = (b - a) / np.maximum(a, b)
    s[cnt[own] == 1] = 0
    return s.mean()
