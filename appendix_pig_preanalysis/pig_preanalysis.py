#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Appendix: exploratory reference-set analysis of porcine lysine acylation data.

Data: iMetaOmics 2026; 3: e70151, Table S2 (sheet 'S2') / PRIDE PXD060645.
      https://doi.org/10.1002/imo2.70151

Input : Table S2 .xlsx (sheet S2, header in row 3; needs openpyxl)
        or the same table exported as TSV.
Output: condition_counts.csv, merge_only_sites.csv,
        results_main.csv, results_sensitivity.csv
"""
import argparse
import math
import os
import sys

import numpy as np
import pandas as pd

COND = ['Lym_0d', 'Lym_1d', 'Lym_4d', 'Lym_7d', 'Ton_0d', 'Ton_1d', 'Ton_4d', 'Ton_7d']
TYPES = ['Ac', 'Cr', 'La', 'Sc']
RNG_SEED = 20261230


def load_table(path):
    if path.lower().endswith('.xlsx'):
        df = pd.read_excel(path, sheet_name='S2', header=2)
    else:
        df = pd.read_csv(path, sep='\t', low_memory=False)
    for c in COND:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df[df['Type'].isin(TYPES)].copy()
    df['site'] = df['Accession']
    df['nq'] = df[COND].notna().sum(axis=1)
    return df


def logc(n, k):
    if k < 0 or k > n:
        return -1e300
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(a, b, c, d):
    n1, n0, m1, n = a + b, c + d, a + c, a + b + c + d
    if n == 0:
        return float('nan')
    lp0 = logc(m1, a) + logc(n - m1, n1 - a) - logc(n, n1)
    lo, hi = max(0, m1 - n0), min(m1, n1)
    tot = 0.0
    for x in range(lo, hi + 1):
        l = logc(m1, x) + logc(n - m1, n1 - x) - logc(n, n1)
        if l <= lp0 + 1e-12:
            tot += math.exp(l)
    return min(1.0, tot)


def loo(df, x, elig_mode='others', complete_sites=None, boot=300, seed=RNG_SEED):
    site_types = df.groupby('site')['Type'].apply(set).to_dict()
    prot = df.drop_duplicates('site').set_index('site')['Protein accession'].to_dict()
    rows = []
    for s, ts in site_types.items():
        if complete_sites is not None and s not in complete_sites:
            continue
        rows.append((s, prot[s], x in ts, len(ts - {x})))
    d = pd.DataFrame(rows, columns=['site', 'prot', 'q', 'o'])
    e = d[d['o'] >= 1].copy() if elig_mode == 'others' else d.copy()
    e['y'] = e['o'] >= 2
    e['qi'] = e['q'].astype(int)
    e['yi'] = e['y'].astype(int)
    e['qy'] = e['qi'] * e['yi']
    n = len(e)
    a = int(e['qy'].sum())
    nq = int(e['qi'].sum())
    ny = int(e['yi'].sum())
    b = nq - a
    c = ny - a
    dd = n - a - b - c
    obs = a / nq if nq else float('nan')
    base = ny / n if n else float('nan')
    orr = (a * dd) / (b * c) if b * c > 0 else float('nan')
    p = fisher_two_sided(a, b, c, dd)
    gp = e.groupby('prot').agg(n=('qi', 'size'), q=('qi', 'sum'), y=('yi', 'sum'), a=('qy', 'sum'))
    nn = gp['n'].values.astype(float)
    qq = gp['q'].values.astype(float)
    yy = gp['y'].values.astype(float)
    aa = gp['a'].values.astype(float)
    bp, cp, dp = qq - aa, yy - aa, nn - qq - yy + aa
    info = (qq > 0) & (qq < nn) & (yy > 0) & (yy < nn)
    rr, ss = aa * dp / nn, bp * cp / nn
    mh = rr.sum() / ss.sum() if ss.sum() > 0 else float('nan')
    o_obs = aa.sum()
    o_exp = (qq * yy / nn).sum()
    idx = np.where(info)[0]
    ci = (float('nan'), float('nan'))
    if len(idx) and boot:
        rng = np.random.default_rng(seed)
        bs = []
        for _ in range(boot):
            k = rng.integers(0, len(idx), len(idx))
            srs = rr[idx][k].sum()
            sss = ss[idx][k].sum()
            if sss > 0:
                bs.append(srs / sss)
        if bs:
            ci = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
    ex1 = (obs - base) * 100
    ex2 = (o_obs - o_exp) / nq * 100 if nq else float('nan')
    return dict(X=x, elig_mode=elig_mode, n_eligible=n, n_query=nq, n_outcome=ny, OR=orr, MH_OR=mh,
                CI_low=ci[0], CI_high=ci[1], obs_query=obs, base=base, excess_pooled_pp=ex1,
                excess_protein_pp=ex2, reduction_pct=(1 - ex2 / ex1) * 100 if ex1 else float('nan'),
                O_protein=o_obs, E_protein=o_exp, informative_proteins=int(info.sum()),
                n_proteins=int(len(gp)), fisher_p=p, a=a, b=b, c=c, d=dd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', default='S2.tsv')
    ap.add_argument('--outdir', default='.')
    ap.add_argument('--boot', type=int, default=300)
    args = ap.parse_args()
    df = load_table(args.input)
    os.makedirs(args.outdir, exist_ok=True)

    # per-condition counts
    rows = []
    for c in COND:
        s = df[df[c].notna()]
        g = s.groupby('site')['Type'].nunique()
        rows.append(dict(condition=c, n_sites=len(g), multi_ge2=int((g >= 2).sum()),
                         **{t: int((s['Type'] == t).sum()) for t in TYPES}))
    pd.DataFrame(rows).to_csv(os.path.join(args.outdir, 'condition_counts.csv'), index=False)

    # union and merge-only
    u = df[df['nq'] > 0]
    st = u.groupby('site')['Type'].apply(set)
    union_multi = set(st[st.apply(len) >= 2].index)
    same = set()
    for c in COND:
        s = df[df[c].notna()]
        g = s.groupby('site')['Type'].apply(set)
        same |= set(g[g.apply(len) >= 2].index)
    only = sorted(union_multi - same)
    sub = u[u['site'].isin(only)]
    out_rows = []
    for s_, gr in sub.groupby('site'):
        percond = []
        for c in COND:
            t = sorted(set(gr.loc[gr[c].notna(), 'Type']))
            if t:
                percond.append(c + ':' + '+'.join(t))
        out_rows.append(dict(site=s_, protein=gr['Protein accession'].iloc[0],
                             types='+'.join(sorted(set(gr['Type']))),
                             conditions=' ; '.join(percond)))
    pd.DataFrame(out_rows).to_csv(os.path.join(args.outdir, 'merge_only_sites.csv'), index=False)

    # main leave-one-out (union, eligible = at least one of the other three)
    main_rows = [loo(u, x, 'others', None, boot=args.boot) for x in TYPES]
    pd.DataFrame(main_rows).to_csv(os.path.join(args.outdir, 'results_main.csv'), index=False)

    # sensitivity: E2 = all acylated sites; E3 = sites with all quantified rows 8/8 non-null
    allcomp = set(u.groupby('site')['nq'].apply(lambda s: (s == 8).all())[lambda b: b].index)
    sens = []
    for x in TYPES:
        sens.append(loo(u, x, 'others', None, boot=args.boot))
        sens.append(loo(u, x, 'all', None, boot=args.boot))
        sens.append(loo(u, x, 'others', allcomp, boot=args.boot))
    sd = pd.DataFrame(sens)
    sd['definition'] = ['E1', 'E2', 'E3'] * len(TYPES)
    sd.to_csv(os.path.join(args.outdir, 'results_sensitivity.csv'), index=False)

    print('union sites %d, multi %d, same-condition multi %d, merge-only %d' % (
        len(st), len(union_multi), len(same), len(only)))
    print(pd.DataFrame(main_rows)[['X', 'n_eligible', 'n_query', 'obs_query', 'base', 'OR', 'MH_OR',
                                    'CI_low', 'CI_high', 'excess_pooled_pp', 'excess_protein_pp',
                                    'reduction_pct', 'informative_proteins']].round(3).to_string(index=False))


if __name__ == '__main__':
    main()