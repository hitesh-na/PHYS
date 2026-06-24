from __future__ import annotations

from pathlib import Path
import math
import numpy as np

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, Arc, FancyBboxPatch
from matplotlib import patheffects

from diagram_schema import DiagramIntent


BLUE = "#1f5bb4"
RED = "#d62728"
GRAY = "#6e6e6e"
LIGHT = "#f7f7f4"
PANEL_EDGE = "#9a9a9a"


def unit(v):
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    if n == 0:
        return v
    return v / n


def setup_ax(ax, title: str = ""):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.axis("off")
    box = FancyBboxPatch(
        (0.015, 0.015), 0.97, 0.97,
        boxstyle="round,pad=0.012,rounding_size=0.025",
        linewidth=1.2,
        edgecolor=PANEL_EDGE,
        facecolor="white",
        zorder=-10,
    )
    ax.add_patch(box)
    if title:
        ax.text(0.5, 0.955, title, ha="center", va="top", fontsize=17, fontweight="bold")


def text(ax, x, y, s, color="black", size=13, ha="center", va="center", italic=False):
    t = ax.text(
        x, y, s,
        color=color,
        fontsize=size,
        ha=ha,
        va=va,
        fontstyle="italic" if italic else "normal",
        zorder=20,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.78, pad=1.2),
    )
    t.set_path_effects([patheffects.withStroke(linewidth=3, foreground="white")])
    return t


def line(ax, a, b, color="black", lw=2, dashed=False, z=5):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls="--" if dashed else "-", zorder=z)


def arrow(ax, a, b, label=None, color="black", lw=2.2, label_offset=(0, 0), label_pos=None, mutation_scale=17):
    ax.annotate(
        "",
        xy=b,
        xytext=a,
        arrowprops=dict(
            arrowstyle="-|>",
            lw=lw,
            color=color,
            mutation_scale=mutation_scale,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=15,
    )
    if label:
        if label_pos is None:
            label_pos = ((a[0] + b[0]) / 2 + label_offset[0], (a[1] + b[1]) / 2 + label_offset[1])
        text(ax, label_pos[0], label_pos[1], label, color=color, size=14, italic=True)


def bob(ax, center, r=0.045, label=None):
    ax.add_patch(Circle(center, r, facecolor="#d8d8d8", edgecolor="black", lw=1.5, zorder=12))
    ax.add_patch(Circle((center[0]-r*0.32, center[1]+r*0.32), r*0.38, facecolor="white", edgecolor="none", alpha=0.35, zorder=13))
    if label:
        text(ax, center[0]+r*1.65, center[1], label, size=14, italic=True)


def block(ax, center, w=0.13, h=0.09, angle_deg=0, label=None, fill="#e8d19f"):
    # Rotated rectangle
    cx, cy = center
    th = math.radians(angle_deg)
    R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
    pts = np.array([[-w/2,-h/2], [w/2,-h/2], [w/2,h/2], [-w/2,h/2]])
    pts = pts @ R.T + np.array([cx, cy])
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor="black", lw=1.6, zorder=10))
    if label:
        text(ax, cx, cy, label, size=12, italic=True)


def legend_panel(fig, items):
    ax = fig.add_axes([0.055, 0.035, 0.89, 0.11])
    ax.axis("off")
    box = FancyBboxPatch(
        (0.0, 0.0), 1.0, 1.0,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        linewidth=1.1,
        edgecolor=PANEL_EDGE,
        facecolor="white",
        transform=ax.transAxes,
    )
    ax.add_patch(box)
    y = 0.76
    x1 = 0.04
    x2 = 0.54
    for i, (sym, desc, color) in enumerate(items[:4]):
        ax.text(x1, y - i*0.22, sym, color=color, fontsize=12.5, fontstyle="italic", transform=ax.transAxes)
        ax.text(x1+0.10, y - i*0.22, "= " + desc, color="black", fontsize=11.5, transform=ax.transAxes)
    for j, (sym, desc, color) in enumerate(items[4:8]):
        ax.text(x2, y - j*0.22, sym, color=color, fontsize=12.5, fontstyle="italic", transform=ax.transAxes)
        ax.text(x2+0.08, y - j*0.22, "= " + desc, color="black", fontsize=11.5, transform=ax.transAxes)


def render_pendulum(intent: DiagramIntent, output_path: str):
    detailed = intent.show_components or intent.mode in {"components", "detailed", "auto"}
    theta = math.radians(intent.angle_deg)
    fig = plt.figure(figsize=(13.2, 8.6), facecolor=LIGHT)

    if detailed:
        ax1 = fig.add_axes([0.045, 0.18, 0.43, 0.76])
        ax2 = fig.add_axes([0.525, 0.18, 0.43, 0.76])
        setup_ax(ax1, "Pendulum scene")
        setup_ax(ax2, "Force diagram at the bob")
    else:
        ax1 = fig.add_axes([0.18, 0.13, 0.64, 0.82])
        ax2 = None
        setup_ax(ax1, "Pendulum force diagram")

    # Scene panel
    pivot = np.array([0.38, 0.82])
    L = 0.56
    bob_c = pivot + L * np.array([math.sin(theta), -math.cos(theta)])
    r = 0.055

    ax1.add_patch(Rectangle((0.12, 0.86), 0.72, 0.035, facecolor="#ead7a6", edgecolor="none", zorder=1))
    ax1.add_patch(Circle(tuple(pivot), 0.018, facecolor="black", edgecolor="black", zorder=12))
    line(ax1, pivot, bob_c, color="black", lw=2.2)
    line(ax1, pivot, (pivot[0], pivot[1]-0.66), color=GRAY, lw=1.3, dashed=True, z=2)
    bob(ax1, bob_c, r=r, label=intent.mass_label)

    # Angle arc
    ax1.add_patch(Arc(tuple(pivot), 0.20, 0.20, theta1=270-intent.angle_deg, theta2=270, color="black", lw=1.2))
    text(ax1, pivot[0]+0.11, pivot[1]-0.16, f"θ = {int(round(intent.angle_deg))}°", size=13)
    text(ax1, (pivot[0]+bob_c[0])/2+0.06, (pivot[1]+bob_c[1])/2+0.03, "L", size=15, italic=True)

    inward = unit(pivot - bob_c)
    outward = -inward
    down = np.array([0, -1.0])
    t_restore = unit(np.array([-math.cos(theta), -math.sin(theta)]))  # for bob right of vertical

    arrow(ax1, bob_c - inward*0.01, bob_c + inward*0.24, "T", BLUE, 2.6, label_offset=(0.04, 0.025))
    arrow(ax1, bob_c + np.array([0, -r*0.15]), bob_c + np.array([0, -0.25]), "mg", RED, 2.4, label_offset=(0.04, -0.03))

    if detailed and ax2 is not None:
        c = np.array([0.50, 0.53])
        bob(ax2, c, r=0.055)
        radial_out = unit(np.array([math.sin(theta), -math.cos(theta)]))
        radial_in = -radial_out
        tangent_restore = unit(np.array([-math.cos(theta), -math.sin(theta)]))

        # dashed local axes
        if intent.show_axes:
            line(ax2, c - radial_out*0.35, c + radial_out*0.35, GRAY, 1.2, True, z=1)
            line(ax2, c - tangent_restore*0.34, c + tangent_restore*0.34, GRAY, 1.2, True, z=1)
            arrow(ax2, c + radial_out*0.08, c + radial_out*0.35, "+r", BLUE, 1.4,
                  label_pos=tuple(c + radial_out*0.41 + np.array([0.03, -0.01])), mutation_scale=12)
            text(ax2, *(c + radial_out*0.48 + np.array([0.05, -0.04])), "(radial outward)", BLUE, 10)
            arrow(ax2, c, c + tangent_restore*0.33, "+t", BLUE, 1.4,
                  label_pos=tuple(c + tangent_restore*0.42 + np.array([-0.03, 0.02])), mutation_scale=12)
            text(ax2, *(c + tangent_restore*0.49 + np.array([-0.05, -0.02])), "(restoring tangent)", BLUE, 10)

        # forces and components
        arrow(ax2, c, c + radial_in*0.36, "T", BLUE, 2.8,
              label_pos=tuple(c + radial_in*0.31 + np.array([-0.05, -0.03])))
        arrow(ax2, c, c + down*0.34, "mg", RED, 2.6,
              label_pos=tuple(c + down*0.42 + np.array([0.04, 0.0])))
        arrow(ax2, c, c + radial_out*0.30, r"$mg\cos\theta$", RED, 2.2,
              label_pos=tuple(c + radial_out*0.42 + np.array([0.10, -0.02])))
        arrow(ax2, c, c + tangent_restore*0.30, r"$mg\sin\theta$", RED, 2.2,
              label_pos=tuple(c + tangent_restore*0.42 + np.array([-0.08, -0.02])))

        # angle marker between vertical and radial outward
        ax2.add_patch(Arc(tuple(c), 0.20, 0.20, theta1=270, theta2=270+intent.angle_deg, color="black", lw=1.0))
        text(ax2, c[0]+0.075, c[1]-0.12, "θ", size=13)

        legend_panel(fig, [
            ("T", "tension, along the string toward the pivot", BLUE),
            ("mg", "weight, vertically downward", RED),
            (r"$mg\cos\theta$", "radial component of weight, outward from pivot", RED),
            (r"$mg\sin\theta$", "tangential restoring component of weight", RED),
            ("+r", "positive radial direction, outward", BLUE),
            ("+t", "positive tangential direction chosen as restoring direction", BLUE),
        ])

    fig.savefig(output_path, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def render_incline_block(intent: DiagramIntent, output_path: str):
    theta = math.radians(intent.angle_deg)
    fig = plt.figure(figsize=(13.2, 8.6), facecolor=LIGHT)
    ax1 = fig.add_axes([0.045, 0.18, 0.43, 0.76])
    ax2 = fig.add_axes([0.525, 0.18, 0.43, 0.76])
    setup_ax(ax1, "Incline scene")
    setup_ax(ax2, "Force diagram")

    # Scene ramp
    base1 = np.array([0.16, 0.25])
    base2 = np.array([0.86, 0.25])
    top = np.array([0.86, 0.25 + math.tan(theta)*0.70])
    ax1.add_patch(Polygon([base1, base2, top], closed=True, facecolor="#f0e2bd", edgecolor="black", lw=1.8))
    line(ax1, base1, top, "black", 2.0)
    u = unit(top - base1)
    n = np.array([-u[1], u[0]])
    center = base1 + u*0.45 + n*0.055
    block(ax1, center, 0.14, 0.09, angle_deg=intent.angle_deg, label="m")

    arrow(ax1, center, center+n*0.22, "N", BLUE, 2.4, label_offset=(0.04, 0.02))
    arrow(ax1, center, center+np.array([0, -0.25]), "mg", RED, 2.4, label_offset=(0.05, -0.02))
    if intent.show_friction:
        arrow(ax1, center, center+u*0.24, "f", "#8c4a00", 2.2, label_offset=(0.02, 0.03))
    text(ax1, 0.78, 0.30, f"θ = {int(round(intent.angle_deg))}°", size=13)

    # FBD panel
    c = np.array([0.50, 0.52])
    block(ax2, c, 0.15, 0.10, angle_deg=intent.angle_deg, label="m", fill="#f4d99e")
    u = np.array([math.cos(theta), math.sin(theta)])
    down_slope = -u
    n = np.array([-math.sin(theta), math.cos(theta)])
    into_plane = -n
    arrow(ax2, c, c+n*0.30, "N", BLUE, 2.6, label_pos=tuple(c+n*0.38))
    arrow(ax2, c, c+np.array([0, -0.34]), "mg", RED, 2.6, label_pos=tuple(c+np.array([0.05, -0.43])))
    if intent.show_friction:
        arrow(ax2, c, c+u*0.28, "f", "#8c4a00", 2.3, label_pos=tuple(c+u*0.36))
    if intent.show_components:
        arrow(ax2, c, c+down_slope*0.28, r"$mg\sin\theta$", RED, 2.1, label_pos=tuple(c+down_slope*0.39 + np.array([-0.04, -0.03])))
        arrow(ax2, c, c+into_plane*0.24, r"$mg\cos\theta$", RED, 2.1, label_pos=tuple(c+into_plane*0.34 + np.array([0.06, -0.03])))
        line(ax2, c-u*0.38, c+u*0.38, GRAY, 1.1, True)
        line(ax2, c-n*0.32, c+n*0.32, GRAY, 1.1, True)
    legend_panel(fig, [
        ("N", "normal force perpendicular to the incline", BLUE),
        ("mg", "weight vertically downward", RED),
        (r"$mg\sin\theta$", "component parallel to the incline", RED),
        (r"$mg\cos\theta$", "component perpendicular to the incline", RED),
        ("f", "friction force when surface is rough", "#8c4a00"),
    ])
    fig.savefig(output_path, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def render_incline_pulley(intent: DiagramIntent, output_path: str):
    theta = math.radians(intent.angle_deg)
    fig = plt.figure(figsize=(14, 8.4), facecolor=LIGHT)
    ax_scene = fig.add_axes([0.035, 0.18, 0.40, 0.76])
    ax_m1 = fig.add_axes([0.455, 0.18, 0.255, 0.76])
    ax_m2 = fig.add_axes([0.725, 0.18, 0.24, 0.76])
    setup_ax(ax_scene, "Incline-pulley scene")
    setup_ax(ax_m1, "FBD of block m₁")
    setup_ax(ax_m2, "FBD of hanging mass m₂")

    # Scene
    base = np.array([0.12, 0.25])
    top = np.array([0.72, 0.25 + math.tan(theta)*0.60])
    right_base = np.array([0.72, 0.25])
    ax_scene.add_patch(Polygon([base, right_base, top], closed=True, facecolor="#f0e2bd", edgecolor="black", lw=1.8))
    line(ax_scene, base, top, "black", 2)
    u = unit(top-base)
    n = np.array([-u[1], u[0]])
    m1 = base + u*0.38 + n*0.055
    block(ax_scene, m1, 0.13, 0.085, intent.angle_deg, "m₁")
    pulley_c = top + np.array([0.06, 0.02])
    ax_scene.add_patch(Circle(tuple(pulley_c), 0.045, facecolor="white", edgecolor="black", lw=1.6))
    m2 = pulley_c + np.array([0.0, -0.35])
    block(ax_scene, m2, 0.10, 0.13, 0, "m₂")
    line(ax_scene, m1 + u*0.08, pulley_c, "black", 1.8)
    line(ax_scene, pulley_c, m2 + np.array([0, 0.07]), "black", 1.8)
    text(ax_scene, 0.65, 0.28, f"θ={int(round(intent.angle_deg))}°", size=12)

    # FBD m1
    c = np.array([0.50, 0.52])
    block(ax_m1, c, 0.18, 0.11, intent.angle_deg, "m₁")
    u = np.array([math.cos(theta), math.sin(theta)])
    n = np.array([-math.sin(theta), math.cos(theta)])
    arrow(ax_m1, c, c+n*0.30, "N", BLUE, 2.5, label_pos=tuple(c+n*0.38))
    arrow(ax_m1, c, c+np.array([0, -0.34]), "m₁g", RED, 2.4, label_pos=tuple(c+np.array([0.08, -0.42])))
    arrow(ax_m1, c, c+u*0.31, "T", BLUE, 2.5, label_pos=tuple(c+u*0.39))
    if intent.show_friction:
        arrow(ax_m1, c, c-u*0.24, "f", "#8c4a00", 2.1, label_pos=tuple(c-u*0.33))
    if intent.show_components:
        arrow(ax_m1, c, c-u*0.27, r"$m_1g\sin\theta$", RED, 2.0, label_pos=tuple(c-u*0.40 + np.array([-0.02, -0.03])))
        arrow(ax_m1, c, c-n*0.23, r"$m_1g\cos\theta$", RED, 2.0, label_pos=tuple(c-n*0.35 + np.array([0.04, -0.02])))

    # FBD m2
    c2 = np.array([0.50, 0.52])
    block(ax_m2, c2, 0.13, 0.16, 0, "m₂")
    arrow(ax_m2, c2, c2+np.array([0, 0.30]), "T", BLUE, 2.6, label_pos=(0.58, 0.83))
    arrow(ax_m2, c2, c2+np.array([0, -0.32]), "m₂g", RED, 2.6, label_pos=(0.62, 0.19))

    legend_panel(fig, [
        ("T", "same rope tension for ideal rope/pulley", BLUE),
        ("N", "normal force on incline block", BLUE),
        ("m₁g", "weight of block on incline", RED),
        ("m₂g", "weight of hanging mass", RED),
        (r"$m_1g\sin\theta$", "parallel component down the incline", RED),
        (r"$m_1g\cos\theta$", "perpendicular component into the incline", RED),
    ])
    fig.savefig(output_path, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def draw_spring(ax, start, end, coils=8, amp=0.025, color="black", lw=2):
    start = np.array(start, float)
    end = np.array(end, float)
    v = end - start
    u = unit(v)
    perp = np.array([-u[1], u[0]])
    pts = [start]
    for i in range(1, coils*2):
        t = i/(coils*2)
        pts.append(start + v*t + perp*(amp if i % 2 else -amp))
    pts.append(end)
    pts = np.array(pts)
    ax.plot(pts[:,0], pts[:,1], color=color, lw=lw, zorder=5)


def render_spring_block(intent: DiagramIntent, output_path: str):
    fig = plt.figure(figsize=(12.5, 7.2), facecolor=LIGHT)
    ax1 = fig.add_axes([0.07, 0.18, 0.41, 0.75])
    ax2 = fig.add_axes([0.53, 0.18, 0.40, 0.75])
    setup_ax(ax1, "Spring-block scene")
    setup_ax(ax2, "FBD of block")
    line(ax1, (0.12,0.33), (0.88,0.33), "black", 2)
    ax1.add_patch(Rectangle((0.10,0.20),0.03,0.28,facecolor="#cfcfcf",edgecolor="black"))
    draw_spring(ax1, (0.13,0.39),(0.48,0.39))
    block(ax1, (0.58,0.39), 0.16, 0.13, 0, "m")
    arrow(ax1, (0.58,0.39),(0.40,0.39), r"$F_s=kx$", RED, 2.5, label_pos=(0.42,0.47))
    arrow(ax1, (0.58,0.46),(0.58,0.68), "N", BLUE, 2.3)
    arrow(ax1, (0.58,0.33),(0.58,0.12), "mg", RED, 2.3)

    c = np.array([0.50,0.50])
    block(ax2, c, 0.18, 0.13, 0, "m")
    arrow(ax2, c, c+np.array([-0.30,0]), r"$F_s$", RED, 2.5, label_pos=(0.15,0.57))
    arrow(ax2, c, c+np.array([0,0.30]), "N", BLUE, 2.5, label_pos=(0.57,0.82))
    arrow(ax2, c, c+np.array([0,-0.30]), "mg", RED, 2.5, label_pos=(0.58,0.17))
    if intent.show_friction:
        arrow(ax2, c, c+np.array([0.23,0]), "f", "#8c4a00", 2.2, label_pos=(0.78,0.57))
    legend_panel(fig, [
        (r"$F_s$", "spring force", RED),
        ("N", "normal force", BLUE),
        ("mg", "weight", RED),
        ("f", "friction if surface is rough", "#8c4a00"),
    ])
    fig.savefig(output_path, dpi=170, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def render_atwood(intent: DiagramIntent, output_path: str):
    fig = plt.figure(figsize=(13.2, 8.2), facecolor=LIGHT)
    ax1 = fig.add_axes([0.05,0.18,0.42,0.75])
    ax2 = fig.add_axes([0.54,0.18,0.18,0.75])
    ax3 = fig.add_axes([0.76,0.18,0.18,0.75])
    setup_ax(ax1, "Atwood machine scene")
    setup_ax(ax2, "FBD m₁")
    setup_ax(ax3, "FBD m₂")
    ax1.add_patch(Rectangle((0.20,0.84),0.60,0.03,facecolor="#ead7a6",edgecolor="none"))
    pulley = np.array([0.50,0.78])
    ax1.add_patch(Circle(tuple(pulley),0.07,facecolor="white",edgecolor="black",lw=1.8))
    line(ax1,(0.43,0.78),(0.34,0.34),"black",2)
    line(ax1,(0.57,0.78),(0.66,0.25),"black",2)
    block(ax1,(0.34,0.26),0.12,0.15,0,"m₁")
    block(ax1,(0.66,0.17),0.12,0.15,0,"m₂")
    arrow(ax1,(0.34,0.34),(0.34,0.52),"T",BLUE,2.3)
    arrow(ax1,(0.34,0.20),(0.34,0.04),"m₁g",RED,2.3)
    arrow(ax1,(0.66,0.25),(0.66,0.43),"T",BLUE,2.3)
    arrow(ax1,(0.66,0.11),(0.66,-0.04),"m₂g",RED,2.3)

    for ax, label in [(ax2,"m₁"),(ax3,"m₂")]:
        c=np.array([0.5,0.5])
        block(ax,c,0.20,0.18,0,label)
        arrow(ax,c,c+np.array([0,0.30]),"T",BLUE,2.6,label_pos=(0.62,0.82))
        arrow(ax,c,c+np.array([0,-0.32]),label+"g",RED,2.6,label_pos=(0.66,0.16))
    legend_panel(fig,[("T","rope tension",BLUE),("m₁g","weight of mass 1",RED),("m₂g","weight of mass 2",RED)])
    fig.savefig(output_path,dpi=170,bbox_inches="tight",facecolor=fig.get_facecolor())
    plt.close(fig)


def render_block_table(intent: DiagramIntent, output_path: str):
    fig = plt.figure(figsize=(10.5,7.0), facecolor=LIGHT)
    ax = fig.add_axes([0.10,0.16,0.80,0.78])
    title = "Block pulled by rope" if intent.pull_is_tension else "Block on horizontal surface"
    setup_ax(ax, title)
    line(ax,(0.12,0.35),(0.88,0.35),"black",2)
    c=np.array([0.50,0.43])
    block(ax,c,0.18,0.12,0,"m")
    arrow(ax,c,c+np.array([0,0.27]),"N",BLUE,2.6,label_pos=(0.56,0.73))
    arrow(ax,c,c+np.array([0,-0.27]),"mg",RED,2.6,label_pos=(0.58,0.13))
    if intent.show_applied_force:
        pull_label = "T" if intent.pull_is_tension else "F"
        arrow(ax,c,c+np.array([0.30,0]),pull_label,BLUE,2.5,label_pos=(0.83,0.50))
        if intent.pull_is_tension:
            line(ax, c+np.array([0.10,0]), c+np.array([0.43,0]), "black", 1.4)
            text(ax,0.79,0.42,"rope",size=10)
    if intent.show_friction:
        arrow(ax,c,c+np.array([-0.25,0]),"f", "#8c4a00",2.4,label_pos=(0.20,0.50))
    fig.savefig(output_path,dpi=170,bbox_inches="tight",facecolor=fig.get_facecolor())
    plt.close(fig)


def render_free_fall(intent: DiagramIntent, output_path: str):
    fig = plt.figure(figsize=(8,8), facecolor=LIGHT)
    ax = fig.add_axes([0.12,0.10,0.76,0.84])
    setup_ax(ax, "Free-fall force diagram")
    c=np.array([0.5,0.55])
    bob(ax,c,0.06,"m")
    arrow(ax,c,c+np.array([0,-0.36]),"mg",RED,2.8,label_pos=(0.58,0.22))
    text(ax,0.5,0.38,"Only gravity acts if air resistance is neglected.",size=12)
    fig.savefig(output_path,dpi=170,bbox_inches="tight",facecolor=fig.get_facecolor())
    plt.close(fig)


def render_generic(intent: DiagramIntent, output_path: str):
    fig = plt.figure(figsize=(9,7), facecolor=LIGHT)
    ax = fig.add_axes([0.12,0.12,0.76,0.80])
    setup_ax(ax, "Generic force diagram")
    c=np.array([0.5,0.5])
    bob(ax,c,0.055,"object")
    if intent.show_weight:
        arrow(ax,c,c+np.array([0,-0.30]),"mg",RED,2.5)
    if intent.show_normal:
        arrow(ax,c,c+np.array([0,0.30]),"N",BLUE,2.5)
    if intent.show_applied_force:
        arrow(ax,c,c+np.array([0.32,0]),"F",BLUE,2.5)
    if intent.show_friction:
        arrow(ax,c,c+np.array([-0.28,0]),"f","#8c4a00",2.3)
    fig.savefig(output_path,dpi=170,bbox_inches="tight",facecolor=fig.get_facecolor())
    plt.close(fig)


def render_intent(intent: DiagramIntent, output_path: str):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    if intent.scenario == "pendulum":
        render_pendulum(intent, output_path)
    elif intent.scenario == "incline_block":
        render_incline_block(intent, output_path)
    elif intent.scenario == "incline_pulley":
        render_incline_pulley(intent, output_path)
    elif intent.scenario == "spring_block":
        render_spring_block(intent, output_path)
    elif intent.scenario == "atwood_machine":
        render_atwood(intent, output_path)
    elif intent.scenario == "block_on_table":
        render_block_table(intent, output_path)
    elif intent.scenario == "free_fall":
        render_free_fall(intent, output_path)
    else:
        render_generic(intent, output_path)
