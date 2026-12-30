"""Monte Carlo 5% critical value of the SNHT statistic T0 (3,000 Gaussian white-noise series per length).
Usage: python3 -I snht_critico.py [n1 n2 ...]"""
import sys, numpy as np
rng = np.random.default_rng(1)
def T0(x):
    z = (x - x.mean())/x.std(); n = len(z); c = np.cumsum(z); k = np.arange(6, n-6)
    m1 = c[k-1]/k; m2 = (c[-1] - c[k-1])/(n-k); return (k*m1**2 + (n-k)*m2**2).max()
for n in [int(a) for a in sys.argv[1:]] or [137, 178, 197, 211, 247]:
    print(n, round(np.quantile([T0(rng.standard_normal(n)) for _ in range(3000)], .95), 2))
