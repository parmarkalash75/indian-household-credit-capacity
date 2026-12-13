"""
Weighted quantile regression in plain numpy (no statsmodels/scipy needed).

Method: the Frisch-Newton interior-point algorithm of Koenker & Portnoy (1997),
translated from Roger Koenker's published rq_fnm/lp_fnm routine (the same algorithm
as method="fn" in R's quantreg package).

Survey weights: the quantile "check" loss is positively homogeneous,
    w * rho_tau(y - x'b) = rho_tau(w*y - (w*x)'b)   for w > 0,
so weighted quantile regression = ordinary quantile regression on rows scaled by w.
"""
import numpy as np


def _bound(v, dv):
    out = np.full(v.shape, 1e20)
    neg = dv < 0
    out[neg] = -v[neg] / dv[neg]
    return out


def _solve(AQ, rhs):
    # least-squares solve of AQ' dy = rhs via p x p normal equations
    return np.linalg.solve(AQ @ AQ.T, AQ @ rhs)


def rq(X, y, tau, w=None, beta=0.99995, small=1e-6, max_it=100):
    """Return coefficient vector b minimising sum_i w_i * rho_tau(y_i - X_i b)."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    if w is not None:
        w = np.asarray(w, float); w = w / w.mean()
        X = X * w[:, None]; y = y * w
    n, p = X.shape
    A = X.T                       # p x n
    c = -y
    u = np.ones(n)
    x = (1 - tau) * u
    b = A @ x
    s = u - x
    yy = np.linalg.lstsq(A.T, c, rcond=None)[0]
    r = c - A.T @ yy
    r = r + 0.001 * (r == 0)
    z = np.where(r > 0, r, 0.0)
    wv = z - r
    gap = c @ x - yy @ b + wv @ u
    it = 0
    while gap > small * max(1.0, abs(c @ x)) and it < max_it:
        it += 1
        q = 1 / (z / x + wv / s)
        r = z - wv
        sq = np.sqrt(q)
        AQ = A * sq
        rhs = sq * r
        dy = _solve(AQ, rhs)
        dx = q * (A.T @ dy - r)
        ds = -dx
        dz = -z * (dx / x + 1)
        dw = -wv * (ds / s + 1)
        fp = min(beta * min(_bound(x, dx).min(), _bound(s, ds).min()), 1)
        fd = min(beta * min(_bound(wv, dw).min(), _bound(z, dz).min()), 1)
        if min(fp, fd) < 1:
            mu = z @ x + wv @ s
            g = (z + fd * dz) @ (x + fp * dx) + (wv + fd * dw) @ (s + fp * ds)
            mu = mu * (g / mu) ** 3 / (2 * n)
            dxdz = dx * dz
            dsdw = ds * dw
            xinv = 1 / x
            sinv = 1 / s
            xi = mu * (xinv - sinv)
            rhs = rhs + sq * (dxdz - dsdw - xi)
            dy = _solve(AQ, rhs)
            dx = q * (A.T @ dy + xi - r - dxdz + dsdw)
            ds = -dx
            dz = mu * xinv - z - xinv * z * dx - dxdz
            dw = mu * sinv - wv - sinv * wv * ds - dsdw
            fp = min(beta * min(_bound(x, dx).min(), _bound(s, ds).min()), 1)
            fd = min(beta * min(_bound(wv, dw).min(), _bound(z, dz).min()), 1)
        x = x + fp * dx
        s = s + fp * ds
        yy = yy + fd * dy
        wv = wv + fd * dw
        z = z + fd * dz
        gap = c @ x - yy @ b + wv @ u
    if it >= max_it:
        raise RuntimeError(f"rq did not converge (tau={tau}, gap={gap})")
    return -yy


def wls(X, y, w):
    """Weighted least squares (for the OLS comparison)."""
    sw = np.sqrt(np.asarray(w, float))
    return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
