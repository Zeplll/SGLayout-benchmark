import gdsfactory as gf

c = gf.Component('hdr_q01_grid_3x3_refs_gold')
child = gf.components.rectangle(size=(8.0, 8.0), layer=(1, 0))
idx = 0
for r in range(3):
    for cc in range(3):
        if idx >= 9:
            continue
        ref = c << child
        ref.move((float(cc) * 20.0, float(r) * 20.0))
        idx += 1

