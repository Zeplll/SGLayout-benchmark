import gdsfactory as gf

c = gf.Component('hdr_q01_grid_3x3_refs_f4')
child = gf.components.rectangle(size=(8.0, 8.0), layer=(1, 0))
for r in range(3):
    for cc in range(3):
        ref = c << child
        dx = float(cc) * 20.0
        dy = float(r) * 20.0
        if r == 2 and cc == 1:
            dx += 10.0
            dy -= 8.0
        ref.move((dx, dy))

