import gdsfactory as gf

c = gf.Component('pss_q01_3x2_sweep_reticle_f3')


def make_ring_variant(radius: float, gap: float) -> gf.Component:
    xs = gf.cross_section.cross_section(
        width=0.5,
        layer=(1, 0),
        port_names=('o1', 'o2'),
        port_types=('optical', 'optical'),
    )
    return gf.components.ring_single(
        radius=radius,
        gap=gap,
        cross_section=xs,
    )


radii = [10.0, 15.0, 20.0]
gaps = [0.1, 0.2]
x_pitch = 60.0
y_pitch = 50.0

for row_idx, radius in enumerate(radii):
    for col_idx, gap in enumerate(gaps):
        ref = c << make_ring_variant(radius=radius, gap=gap)
        ref.move((float(col_idx) * x_pitch, float(row_idx) * y_pitch))

c = c.flatten()

