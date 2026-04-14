import gdsfactory as gf

p = gf.Path()
p.append(gf.path.straight(length=40.0))
p.append(gf.path.arc(radius=15.0, angle=90.0))
p.append(gf.path.straight(length=30.0))
p.append(gf.path.arc(radius=15.0, angle=-90.0))
p.append(gf.path.straight(length=40.0))

xs = gf.cross_section.cross_section(
    width=2.0,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
    cladding_layers=[(2, 0)],
    cladding_offsets=[2.0],
)

c = gf.Component('bcm_q02_conformal_halo_gold')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

