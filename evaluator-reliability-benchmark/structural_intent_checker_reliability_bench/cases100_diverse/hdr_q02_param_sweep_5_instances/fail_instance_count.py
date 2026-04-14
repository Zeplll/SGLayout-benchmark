import gdsfactory as gf

c = gf.Component('hdr_q02_param_sweep_5_instances_f2')
child = gf.components.rectangle(size=(8.0, 8.0), layer=(1, 0))
idx = 0
for r in range(1):
    for cc in range(5):
        if idx >= 4:
            continue
        ref = c << child
        ref.move((float(cc) * 35.0, float(r) * 20.0))
        idx += 1

