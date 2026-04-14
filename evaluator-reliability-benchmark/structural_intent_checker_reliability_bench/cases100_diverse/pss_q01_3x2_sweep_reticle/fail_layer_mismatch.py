import gdsfactory as gf

c = gf.Component('pss_q01_3x2_sweep_reticle_f4')
child = gf.components.rectangle(size=(8.0, 8.0), layer=(2, 0))
idx = 0
for r in range(3):
    for cc in range(2):
        if idx >= 6:
            continue
        ref = c << child
        ref.move((float(cc) * 40.0, float(r) * 40.0))
        idx += 1

