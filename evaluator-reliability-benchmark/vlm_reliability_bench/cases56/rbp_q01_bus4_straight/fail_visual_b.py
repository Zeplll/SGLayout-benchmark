import gdsfactory as gf
import math


c = gf.Component("rbp_q01_bus4_straight_fail_visual_b")


def add_lane(
    component: gf.Component,
    p0: tuple[float, float],
    p1: tuple[float, float],
    width: float,
    layer: tuple[int, int],
) -> None:
    dx = float(p1[0]) - float(p0[0])
    dy = float(p1[1]) - float(p0[1])
    length = math.hypot(dx, dy)
    nx = -dy / length
    ny = dx / length
    hw = float(width) / 2.0
    component.add_polygon(
        [
            (p0[0] + nx * hw, p0[1] + ny * hw),
            (p1[0] + nx * hw, p1[1] + ny * hw),
            (p1[0] - nx * hw, p1[1] - ny * hw),
            (p0[0] - nx * hw, p0[1] - ny * hw),
        ],
        layer=layer,
    )


input_pitch = 10.0
output_y_shift = 50.0
for idx in range(4):
    y_in = float(idx) * input_pitch
    y_out = y_in + output_y_shift
    if idx == 2:
        add_lane(c, (0.0, y_in), (110.0, y_in + 22.0), width=0.5, layer=(1, 0))
        add_lane(c, (145.0, y_in + 29.0), (250.0, y_out), width=0.5, layer=(1, 0))
    else:
        add_lane(c, (0.0, y_in), (250.0, y_out), width=0.5, layer=(1, 0))
    c.add_port(
        f"in_{idx}",
        center=(0.0, y_in),
        width=0.5,
        orientation=180.0,
        layer=(1, 0),
        port_type="optical",
    )
    c.add_port(
        f"out_{idx}",
        center=(250.0, y_out),
        width=0.5,
        orientation=0.0,
        layer=(1, 0),
        port_type="optical",
    )


