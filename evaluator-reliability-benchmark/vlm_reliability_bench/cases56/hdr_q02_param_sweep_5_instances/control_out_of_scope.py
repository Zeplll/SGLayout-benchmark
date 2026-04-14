import gdsfactory as gf

c = gf.Component('hdr_q02_param_sweep_5_instances_f3')


def make_ring_variant(radius: float) -> gf.Component:
    xs = gf.cross_section.cross_section(
        width=0.5,
        layer=(1, 0),
        port_names=('o1', 'o2'),
        port_types=('optical', 'optical'),
    )
    return gf.components.ring_single(
        radius=radius,
        gap=0.2,
        cross_section=xs,
    )


radii = [10.0, 20.0, 30.0, 40.0, 50.0]
x_cursor = 0.0
for radius in radii:
    ref = c << make_ring_variant(radius=radius)
    ref.move((x_cursor, 0.0))
    x_cursor += 140.0

c = c.flatten()

