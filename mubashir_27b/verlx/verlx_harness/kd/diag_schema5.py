"""PROPOSED DIAG_SCHEMA 5: amendment B's noise-aware teacher ceiling with a resolution guard and K-realisation averaging.

STATUS: PROPOSED (docs/kd_phase5_9_20261102/amend_AB/AMEND_B_NOISE_PROPOSED.md). First reviewed as a module by Fable
f4d5ecbd (FABLE_V2_STRESS_REVIEW.md section 2); revision 2 applies its changes (guard on b_1, lazy K, tests).
Nothing here is approved, frozen, signed or wired into trainer.py. The trainer still runs DIAG_SCHEMA 3 with
DIAG_TOLERANCES frozen for lam = 0.5 only. Standalone (stdlib only, no torch, no import of trainer), like
diag_schema4.py, so it can be applied post hoc to logged numbers and reviewed on its own. It must agree with the
evidence rescorer amend_rescore.py in --v2 mode (tests/test_kd_diag_schema5.py checks that on the measured CPU data).

Inputs for one diagnosed step (the trainer's own quantities):
    lam, a = ||g_ce||, t = ||g_total applied||, delta = ||g_ce(scale 3) - g_ce(scale 1)|| / (sqrt 2 a)
    res1  = ||lam g_ce + (1 - lam) g_teacher - g_total||       K = 1, against the APPLIED total
    b_1 = ||g_teacher|| (K = 1); and only for the CHOSEN K: b_K = ||mean_K g_teacher||, t_K = ||mean_K g_total||,
    res_K = the residual of the K-averaged passes (BKall: against the mean of K total realisations, the applied one
    included). Lazy K (review f4d5ecbd 2.5): K is chosen from K = 1 quantities before any extra pass runs.
Rule (BKall):
    1. schema 3's applied checks at K = 1: res1 / t <= 0.05 and res1 / pred1 <= 3,
       pred1 = delta sqrt((lam a)^2 + ((1 - lam) b_1)^2 + t^2)                         (review B1)
    2. GUARD (a prediction, not a measurement): the smallest K in KS with rho_K = pg_K / B_1 <= RHO_STAR,
       pg_K = delta sqrt((A^2 + B_1^2 + t^2) / K), B_1 = (1 - lam) b_1; none -> STOP (unresolvable, fail closed)
    3. at that K, with pred_K = delta sqrt((A^2 + B_K^2 + t^2) / K) and B_K = (1 - lam) b_K:
       res_K / t_K <= 0.05, res_K / pred_K <= 3, and the noise-aware teacher rule res_K^2 - (C pred_K)^2 <= (TAU B_K)^2.
       If round-off is NOT independent across realisations the guard still passes; the failure then shows as a high
       q_K = res_K / pred_K (the q check, or a false stop of the teacher rule). Independence is G_B's GB1 to test.
Constants: C 1.5, TAU 0.03, RHO_STAR from q_min 0.5 (= 0.028284), KS (1, 2, 4, 8).
"""
from __future__ import annotations

import math

DIAG_SCHEMA_PROPOSED = 5
C, TAU, Q_MIN = 1.5, 0.03, 0.5
TOTAL_MAX, Q_MAX = 0.05, 3.0
KS = (1, 2, 4, 8)
# Long rows (more than LONG_ROW_TOKENS scored tokens) may use only K in LONG_ROW_KS, exactly as G_B measured them
# (gb_probe.SHORT_TOKENS / K_LONG; Fable 4162a0d4 change 1): a drifted long row can never take 4 or 8 realisations of a
# 10-11k-token forward and backward in a regime G_B never measured. Unresolvable at K <= 2 fails closed (STOP).
LONG_ROW_TOKENS = 2500
LONG_ROW_KS = (1, 2)


def ks_for(tokens: int) -> tuple:
    """The realisation counts a step of `tokens` scored tokens may use (a prefix of KS)."""
    return LONG_ROW_KS if tokens > LONG_ROW_TOKENS else KS
STATUS = "PROPOSED (amendment B, DRAFT); not wired into trainer.py; not approved, frozen or signed"


def rho_star(q_min: float = Q_MIN) -> float:
    """The resolution bound: a 5% teacher defect stops at q0 = q_min when pred / B < rho_star."""
    return math.sqrt((0.05 ** 2 - TAU ** 2) / (C ** 2 - q_min ** 2))


RHO_STAR = rho_star()


def _finite_pos(*xs) -> bool:
    return all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x > 0 for x in xs)


def pred_k(lam: float, a: float, b_k: float, t: float, delta: float, k: int) -> float:
    """BKall round-off prediction: every pass averaged over k independent realisations."""
    A, B = lam * a, (1 - lam) * b_k
    return delta * math.sqrt((A * A + B * B + t * t) / k)


def choose_k(lam: float, a: float, b1: float, t: float, delta: float, ks: tuple = KS) -> int | None:
    """The smallest K in ks whose predicted rho_K = pred_k(b_1, K) / ((1 - lam) b_1) <= RHO_STAR, from K = 1
    quantities only; None = unresolvable (the step fails closed). ks: the realisation counts that may be used (a
    prefix of KS; G_B measures K <= 2 on long rows)."""
    B = (1 - lam) * b1
    for k in ks:
        if pred_k(lam, a, b1, t, delta, k) / B <= RHO_STAR:
            return k
    return None


def problem(lam: float, a: float, t: float, delta: float, res1: float, b_by_k: dict, res_by_k: dict,
            t_by_k: dict, ks: tuple = KS) -> str | None:
    """Why the step's split cannot be trusted under the proposed schema 5 (None = pass). Fail closed on bad input.
    ks: the measured realisation counts, a non-empty prefix of KS (default all of KS)."""
    if not (isinstance(lam, (int, float)) and 0 < lam < 1):
        return f"lam {lam} outside (0, 1)"
    if not ks or tuple(ks) != KS[:len(ks)]:
        return f"ks {ks} is not a non-empty prefix of {KS}"
    if not _finite_pos(a, t, delta, b_by_k.get(1)):
        return "non-finite or non-positive norm or reference"
    if not (isinstance(res1, (int, float)) and math.isfinite(res1) and res1 >= 0):
        return "invalid applied residual"
    p1 = delta * math.sqrt((lam * a) ** 2 + ((1 - lam) * b_by_k[1]) ** 2 + t * t)
    if not res1 / t <= TOTAL_MAX:
        return f"applied residual / total {res1 / t:.4g} > {TOTAL_MAX}"
    if not res1 / p1 <= Q_MAX:
        return f"applied residual / round-off prediction {res1 / p1:.4g} > {Q_MAX}"
    k = choose_k(lam, a, b_by_k[1], t, delta, tuple(ks))
    if k is None:
        return f"unresolvable: pred / ((1 - lam) b) > {RHO_STAR:.6f} at every K in {tuple(ks)}"
    rk, tk = res_by_k.get(k), t_by_k.get(k)
    if not (isinstance(rk, (int, float)) and math.isfinite(rk) and rk >= 0) or not _finite_pos(tk, b_by_k.get(k)):
        return f"invalid K = {k} residual, total or teacher norm"
    pk, B = pred_k(lam, a, b_by_k[k], t, delta, k), (1 - lam) * b_by_k[k]
    if not rk / tk <= TOTAL_MAX:
        return f"K = {k} residual / total {rk / tk:.4g} > {TOTAL_MAX}"
    if not rk / pk <= Q_MAX:
        return f"K = {k} residual / round-off prediction {rk / pk:.4g} > {Q_MAX}"
    if rk * rk - (C * pk) ** 2 > (TAU * B) ** 2:
        ex = math.sqrt(rk * rk - (C * pk) ** 2) / B
        return f"K = {k} noise-subtracted teacher ratio {ex:.4g} > {TAU}"
    return None


def utilisation(lam: float, a: float, t: float, delta: float, res1: float, b_by_k: dict, res_by_k: dict,
                t_by_k: dict, ks: tuple = KS) -> float:
    """The largest rule quantity over its bound (> 1 = stop), as amend_rescore.decide(..., "BKall", ..., v2=True)
    reports it; inf when unresolvable. Assumes valid inputs (call problem() first for the fail-closed decision)."""
    p1 = delta * math.sqrt((lam * a) ** 2 + ((1 - lam) * b_by_k[1]) ** 2 + t * t)
    u = [res1 / t / TOTAL_MAX, res1 / p1 / Q_MAX]
    k = choose_k(lam, a, b_by_k[1], t, delta, tuple(ks))
    if k is None:
        return math.inf
    rk, tk = res_by_k[k], t_by_k[k]
    pk, B = pred_k(lam, a, b_by_k[k], t, delta, k), (1 - lam) * b_by_k[k]
    u += [rk / tk / TOTAL_MAX, rk / pk / Q_MAX, math.sqrt(max(0.0, rk * rk - (C * pk) ** 2)) / (TAU * B)]
    return max(u)
