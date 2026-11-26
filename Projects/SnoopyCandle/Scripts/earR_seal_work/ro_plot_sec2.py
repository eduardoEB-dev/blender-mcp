H = np.load('hat.npz'); D['hat_V'] = H['V']; D['hat_T'] = H['T']; STY['hat'] = ('tab:olive', 1.2, 'hat GreenCurve (seated, lifted live)')
plot('band_y0.png', 'Seal top band - vertical section y=0 (x-z), 8 mm window. Floor plane h=552.39 runs up to brim', (508.0, 0.0, 261.0), (0, 1, 0), (1, 0, 0), 4.5, (507.35, 0.55, 259.54),
     notes=[((507.6, 0, 259.3), '34 mm seal edge z 259.50')], keys=['ear', 'cutter', 'sealed', 'orig', 'R1G', 'brim', 'hat'])
plot('band_y0_zoom.png', 'Seal top band - section y=0, 1 mm window at the cap/strip contact (cutter cap vs kept strip)', (507.48, 0.0, 259.95), (0, 1, 0), (1, 0, 0), 0.5, None,
     keys=['ear', 'cutter', 'sealed', 'orig', 'R1G'])
plot('band_z260.png', 'Seal top band - horizontal section z=260.0 (x-y): slot walls y~-17 / +18 and floor strip', (510.0, 0.0, 260.0), (0, 0, 1), (1, 0, 0), 21, None,
     keys=['ear', 'cutter', 'sealed', 'orig', 'R1G', 'hat'])
plot('band_z260_back.png', 'Top-back corner - horizontal section z=260.0, 2 mm window at y=+18', (514.0, 18.0, 260.0), (0, 0, 1), (1, 0, 0), 1.5, None,
     keys=['ear', 'cutter', 'sealed', 'orig', 'R1G'])
