"""Synthetic price models: GBM (joint), jump-diffusion, Ornstein-Uhlenbeck and Markov switching.

All return close paths of shape (n, T) starting at `p0`; time step is one trading day.
"""
from __future__ import annotations

import numpy as np


def gbm_joint(mu: np.ndarray, sigma: np.ndarray, corr: np.ndarray, T: int, n: int,
              rng: np.random.Generator, p0: float = 100.0) -> np.ndarray:
    """Correlated GBM for A assets with daily log drift `mu` and vol `sigma`. Returns (n, A, T)."""
    A = len(mu)
    L = np.linalg.cholesky(corr)
    z = rng.standard_normal((n, T - 1, A)) @ L.T
    logr = mu + sigma * z
    paths = p0 * np.exp(np.concatenate([np.zeros((n, 1, A)), np.cumsum(logr, axis=1)], axis=1))
    return paths.transpose(0, 2, 1)


def gbm(mu: float, sigma: float, T: int, n: int, rng, p0: float = 100.0) -> np.ndarray:
    return gbm_joint(np.array([mu]), np.array([sigma]), np.eye(1), T, n, rng, p0)[:, 0]


def jump_diffusion(mu: float, sigma: float, lam: float, jump_mean: float, jump_sd: float,
                   T: int, n: int, rng, p0: float = 100.0) -> np.ndarray:
    """GBM plus Poisson jumps (daily intensity `lam`) with normal log-jump sizes."""
    logr = mu + sigma * rng.standard_normal((n, T - 1))
    k = rng.poisson(lam, (n, T - 1))
    logr += k * jump_mean + np.sqrt(k) * jump_sd * rng.standard_normal((n, T - 1))
    return p0 * np.exp(np.concatenate([np.zeros((n, 1)), np.cumsum(logr, axis=1)], axis=1))


def ou_price(theta: float, sigma: float, T: int, n: int, rng, p0: float = 100.0) -> np.ndarray:
    """Log price mean-reverting to log(p0) at speed `theta` per day."""
    x = np.zeros((n, T))
    for t in range(1, T):
        x[:, t] = x[:, t - 1] - theta * x[:, t - 1] + sigma * rng.standard_normal(n)
    return p0 * np.exp(x)


def markov_switching(mus, sigmas, P: np.ndarray, T: int, n: int, rng, p0: float = 100.0):
    """Regime-switching GBM. Returns (close (n, T), states (n, T))."""
    mus, sigmas = np.asarray(mus), np.asarray(sigmas)
    K = len(mus)
    s = np.zeros((n, T), int)
    cum = np.cumsum(P, axis=1)
    u = rng.random((n, T))
    for t in range(1, T):
        s[:, t] = np.minimum((u[:, t, None] > cum[s[:, t - 1]]).sum(1), K - 1)
    logr = mus[s[:, 1:]] + sigmas[s[:, 1:]] * rng.standard_normal((n, T - 1))
    close = p0 * np.exp(np.concatenate([np.zeros((n, 1)), np.cumsum(logr, axis=1)], axis=1))
    return close, s
