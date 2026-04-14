import gdsfactory as gf

p = gf.Path()
p.append(gf.path.straight(length=40.0))
p.append(gf.path.arc(radius=15.0, angle=90.0))
p.append(gf.path.straight(length=30.0))
p.append(gf.path.arc(radius=15.0, angle=-90.0))
p.append(gf.path.straight(length=40.0))

xs = gf.cross_section.cross_section(
    width=0.55,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
)

c = gf.Component('pcc_q01_waveguide_len_width_layer_gold')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

