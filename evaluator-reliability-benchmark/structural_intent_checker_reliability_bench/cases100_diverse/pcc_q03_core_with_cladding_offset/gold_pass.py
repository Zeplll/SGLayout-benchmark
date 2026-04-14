import gdsfactory as gf

p = gf.Path()
p.append(gf.path.straight(length=120.0))

xs = gf.cross_section.cross_section(
    width=0.55,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
    cladding_layers=[(2, 0)],
    cladding_offsets=[1.5],
)

c = gf.Component('pcc_q03_core_with_cladding_offset_gold')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

