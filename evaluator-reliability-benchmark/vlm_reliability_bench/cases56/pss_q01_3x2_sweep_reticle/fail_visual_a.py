import gdsfactory as gf

c = gf.Component('pss_q01_3x2_sweep_reticle_f2')
child = gf.components.rectangle(size=(8.0, 8.0), layer=(1, 0))
idx = 0
for r in range(3):
    for cc in range(2):
        if idx >= 6:
            continue
        ref = c << child
        ref.move((float(cc) * 6.0, float(r) * 6.0))
        idx += 1

