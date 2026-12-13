"""The two hand-written solvers, tested on synthetic data (no survey data needed)."""
import numpy as np
import kproto as kp
import wqr


def weighted_quantile(y, w, tau):
    o = np.argsort(y); y, w = y[o], w[o]
    c = np.cumsum(w) / w.sum()
    return y[np.searchsorted(c, tau)]


def check_loss(X, y, b, tau, w):
    r = y - X @ b
    return np.sum(w * r * (tau - (r < 0)))


def test_intercept_only_is_weighted_quantile():
    rng = np.random.default_rng(0)
    y = rng.lognormal(size=801); w = rng.uniform(0.5, 3, size=801)
    for tau in (0.1, 0.5, 0.9):
        b = wqr.rq(np.ones((len(y), 1)), y, tau, w)
        assert abs(b[0] - weighted_quantile(y, w, tau)) < 1e-4


def test_rq_minimises_check_loss():
    rng = np.random.default_rng(1)
    n = 2000
    X = np.column_stack([np.ones(n), rng.normal(size=n), rng.normal(size=n)])
    y = X @ [1.0, -0.5, 0.2] + rng.standard_t(3, size=n)
    w = rng.uniform(0.2, 5, size=n)
    for tau in (0.25, 0.75):
        b = wqr.rq(X, y, tau, w)
        base = check_loss(X, y, b, tau, w)
        for _ in range(200):  # no nearby coefficient vector does better
            assert check_loss(X, y, b + rng.normal(scale=0.01, size=3), tau, w) >= base - 1e-6
        below = np.sum(w * (y < X @ b)) / w.sum()
        assert abs(below - tau) < 0.01


def test_integer_weights_equal_repeated_rows():
    rng = np.random.default_rng(2)
    n = 300
    X = np.column_stack([np.ones(n), rng.normal(size=n)])
    y = X @ [2.0, 1.0] + rng.normal(size=n)
    w = rng.integers(1, 4, size=n)
    bw = wqr.rq(X, y, 0.5, w.astype(float))
    br = wqr.rq(np.repeat(X, w, 0), np.repeat(y, w), 0.5)
    assert np.allclose(check_loss(X, y, bw, 0.5, w), check_loss(X, y, br, 0.5, w), rtol=1e-6)


def synthetic_mixed(seed=3, per=400):
    rng = np.random.default_rng(seed)
    centres = np.array([[-4, -4], [0, 4], [4, -4]])
    truth = np.repeat(np.arange(3), per)
    Xn = centres[truth] + rng.normal(scale=0.5, size=(len(truth), 2))
    Xc = np.column_stack([truth, (truth + 1) % 3])  # categories agree with the clusters
    flip = rng.random(len(truth)) < 0.1
    Xc[flip, 0] = rng.integers(0, 3, flip.sum())
    return Xn, Xc.astype(int), truth


def test_kproto_recovers_clear_clusters():
    Xn, Xc, truth = synthetic_mixed()
    w = np.ones(len(truth))
    res = kp.fit(Xn, Xc, w, k=3, gamma=0.5, n_init=5, seed=0)
    assert kp.adjusted_rand(res["labels"], truth) > 0.99


def test_kproto_weights_match_repeated_rows():
    Xn, Xc, truth = synthetic_mixed(seed=4, per=150)
    w = np.random.default_rng(5).integers(1, 4, len(truth)).astype(float)
    a = kp.fit(Xn, Xc, w, k=3, gamma=0.5, n_init=5, seed=0)
    b = kp.fit(np.repeat(Xn, w.astype(int), 0), np.repeat(Xc, w.astype(int), 0),
               np.ones(int(w.sum())), k=3, gamma=0.5, n_init=5, seed=0)
    assert abs(a["cost"] - b["cost"]) / b["cost"] < 1e-6


def test_adjusted_rand_basics():
    a = np.array([0, 0, 1, 1, 2, 2])
    assert np.isclose(kp.adjusted_rand(a, a), 1.0)
    assert np.isclose(kp.adjusted_rand(a, (a + 1) % 3), 1.0)  # label names don't matter
    rng = np.random.default_rng(6)
    x, y = rng.integers(0, 4, 5000), rng.integers(0, 4, 5000)
    assert abs(kp.adjusted_rand(x, y)) < 0.01
