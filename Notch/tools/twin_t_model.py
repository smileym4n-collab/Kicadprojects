"""Nodal model of the trimmed twin-T.

IN is driven at 1 V, INV at -1 V (inverter). Trim pots sit across IN-INV; each
wiper feeds the C-arm midpoint CT through a resistor (in-phase injection) or a
capacitor (quadrature injection).
"""
import numpy as np

def H(f, p, trims, extra=None):
    """Return V(OUT)/V(IN).

    p: dict of part values.  trims: list of (kind, Zval, Rpot, a) where kind is
    'R' or 'C', a in [0,1] is wiper position from IN (0) to INV (1).
    """
    w = 2*np.pi*f
    jw = 1j*w
    names = ['RT', 'CT', 'OUT'] + [f'W{i}' for i in range(len(trims))]
    idx = {n: i for i, n in enumerate(names)}
    N = len(names)
    Y = np.zeros((N, N), complex)
    I = np.zeros(N, complex)
    src = {'IN': 1.0, 'INV': -1.0, 'GND': 0.0}

    def add(a, b, y):
        for n1, n2 in ((a, b), (b, a)):
            if n1 in idx:
                Y[idx[n1], idx[n1]] += y
                if n2 in idx:
                    Y[idx[n1], idx[n2]] -= y
                else:
                    I[idx[n1]] += y*src[n2]

    add('IN', 'RT', 1/p['R1'])
    add('RT', 'OUT', 1/p['R2'])
    add('RT', 'GND', jw*p['C3'])
    add('IN', 'CT', jw*p['C1'])
    add('CT', 'OUT', jw*p['C2'])
    add('CT', 'GND', 1/p['R3'])
    add('OUT', 'GND', jw*p.get('Cload', 0) + 1/p.get('Rload', 1e15))
    add('IN', 'OUT', jw*p.get('Cstray', 0))
    for i, (kind, z, rp, a) in enumerate(trims):
        W = f'W{i}'
        a = min(max(a, 1e-9), 1-1e-9)
        add('IN', W, 1/(a*rp))
        add(W, 'INV', 1/((1-a)*rp))
        add(W, 'CT', 1/z if kind == 'R' else jw*z)
    if extra:
        extra(add, jw)
    v = np.linalg.solve(Y, I)
    return v[idx['OUT']], v, idx
