# parts.py
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Scale multiplier for supersampling (2x for razor-sharp antialiasing)
SCALE = 2

def scale_pt(pt):
    return (int(pt[0] * SCALE), int(pt[1] * SCALE))

def scale_val(v):
    return int(v * SCALE)

def draw_marker_line(draw, points, color, width=2, joint="curve"):
    scaled_pts = [scale_pt(p) for p in points]
    draw.line(scaled_pts, fill=color, width=scale_val(width), joint=joint)

def draw_marker_polygon(draw, points, fill=None, outline=None, width=2):
    scaled_pts = [scale_pt(p) for p in points]
    draw.polygon(scaled_pts, fill=fill, outline=outline, width=scale_val(width) if outline else 0)

def draw_marker_arc(draw, center, r, start_deg, end_deg, color, width=2):
    cx, cy = center
    box = [(cx - r) * SCALE, (cy - r) * SCALE, (cx + r) * SCALE, (cy + r) * SCALE]
    draw.arc(box, start=start_deg, end=end_deg, fill=color, width=scale_val(width))

def draw_marker_circle(draw, center, r, fill=None, outline=None, width=2):
    cx, cy = center
    box = [(cx - r) * SCALE, (cy - r) * SCALE, (cx + r) * SCALE, (cy + r) * SCALE]
    draw.ellipse(box, fill=fill, outline=outline, width=scale_val(width) if outline else 0)

def draw_hatch_pattern(draw, points, color, spacing=10, angle=45):
    # Mechanical drafting cross-hatching inside a polygon
    pts = np.array([scale_pt(p) for p in points], dtype=np.int32)
    min_x, min_y = np.min(pts, axis=0)
    max_x, max_y = np.max(pts, axis=0)
    rad = math.radians(angle)
    dx = spacing * SCALE * math.cos(rad)
    dy = spacing * SCALE * math.sin(rad)
    
    from PIL import ImagePath
    poly = ImagePath.Path(pts)
    
    diag = math.hypot(max_x - min_x, max_y - min_y)
    for k in range(int(-diag // spacing), int(diag // spacing) + 1):
        offset = k * spacing * SCALE
        p1 = (min_x + offset, min_y)
        p2 = (min_x + offset + diag * math.cos(rad), min_y + diag * math.sin(rad))
        # Simple clipping inside bounding box for lines
        # Drawing fine drafting lines
        draw.line([p1, p2], fill=color, width=1)

# --- FONT HELPER ---
def get_font(size, bold=False):
    try:
        if bold:
            return ImageFont.truetype("DejaVuSans-Bold.ttf", int(size * SCALE))
        return ImageFont.truetype("DejaVuSans.ttf", int(size * SCALE))
    except:
        return ImageFont.load_default()

# --- MECHANICAL COMPONENTS ---

def draw_pedal_assembly(draw, x, y, depression=0.0):
    # x, y is the top pivot point
    # depression: 0.0 to 1.0
    max_angle = math.radians(18)
    angle = math.radians(-10) + depression * max_angle
    
    # Pivot bracket
    bracket_pts = [(x-25, y-20), (x+25, y-20), (x+15, y+10), (x-15, y+10)]
    draw_marker_polygon(draw, bracket_pts, fill="#E6E6FA", outline="#1E293B", width=2.5)
    draw_marker_circle(draw, (x, y), 8, fill="#94A3B8", outline="#1E293B", width=2)
    
    # Pedal arm
    arm_len = 160
    pedal_x = x + arm_len * math.sin(angle)
    pedal_y = y + arm_len * math.cos(angle)
    
    # Linkage pivot on arm
    link_pivot_dist = 60
    lp_x = x + link_pivot_dist * math.sin(angle)
    lp_y = y + link_pivot_dist * math.cos(angle)
    
    # Draw curved metal pedal arm
    arm_pts = [
        (x - 6, y),
        (lp_x - 7, lp_y),
        (pedal_x - 8, pedal_y - 10),
        (pedal_x - 12, pedal_y),
        (pedal_x + 10, pedal_y),
        (pedal_x + 6, pedal_y - 10),
        (lp_x + 7, lp_y),
        (x + 6, y)
    ]
    draw_marker_polygon(draw, arm_pts, fill="#CBD5E1", outline="#1E293B", width=2.5)
    
    # Foot pad
    pad_angle = angle + math.radians(15)
    pw, ph = 18, 45
    pad_corners = [
        (pedal_x - pw*math.cos(pad_angle) - ph*math.sin(pad_angle)/2, pedal_y - pw*math.sin(pad_angle) + ph*math.cos(pad_angle)/2),
        (pedal_x + pw*math.cos(pad_angle) - ph*math.sin(pad_angle)/2, pedal_y + pw*math.sin(pad_angle) + ph*math.cos(pad_angle)/2),
        (pedal_x + pw*math.cos(pad_angle) + ph*math.sin(pad_angle)/2, pedal_y + pw*math.sin(pad_angle) - ph*math.cos(pad_angle)/2),
        (pedal_x - pw*math.cos(pad_angle) + ph*math.sin(pad_angle)/2, pedal_y - pw*math.sin(pad_angle) - ph*math.cos(pad_angle)/2),
    ]
    draw_marker_polygon(draw, pad_corners, fill="#334155", outline="#0F172A", width=3)
    # Pad ridges
    for i in [-12, -4, 4, 12]:
        rx = pedal_x + i * math.sin(pad_angle)
        ry = pedal_y - i * math.cos(pad_angle)
        draw_marker_line(draw, [(rx-10, ry), (rx+10, ry)], "#64748B", width=2)
    
    # Return Spring
    spring_start = (x - 20, y + 40)
    spring_end = (lp_x - 12, lp_y)
    draw_spring(draw, spring_start, spring_end, coils=8, width=16, color="#64748B")
    
    # Pushrod connecting to master cylinder
    rod_end_x = lp_x + 65 + depression * 22
    draw_marker_line(draw, [(lp_x, lp_y), (rod_end_x, lp_y)], "#334155", width=6)
    draw_marker_circle(draw, (lp_x, lp_y), 5, fill="#F1F5F9", outline="#0F172A", width=2)
    draw_marker_circle(draw, (rod_end_x, lp_y), 4, fill="#64748B")
    
    return lp_x, lp_y, rod_end_x

def draw_spring(draw, start, end, coils=8, width=14, color="#475569"):
    sx, sy = start
    ex, ey = end
    length = math.hypot(ex - sx, ey - sy)
    angle = math.atan2(ey - sy, ex - sx)
    
    pts = [start]
    for i in range(coils * 2):
        t = (i + 0.5) / (coils * 2)
        px = sx + t * (ex - sx)
        py = sy + t * (ey - sy)
        side = 1 if i % 2 == 0 else -1
        offset_x = -side * width * math.sin(angle)
        offset_y = side * width * math.cos(angle)
        pts.append((px + offset_x, py + offset_y))
    pts.append(end)
    draw_marker_line(draw, pts, color, width=2.5)

def draw_master_cylinder(draw, x, y, depression=0.0):
    # x, y is the flange where pushrod enters
    w_body, h_body = 150, 42
    
    # Reservoir (on top)
    res_x = x + 35
    res_y = y - 48
    res_w, res_h = 95, 45
    # Cap
    draw_marker_polygon(draw, [(res_x+15, res_y-6), (res_x+80, res_y-6), (res_x+76, res_y), (res_x+19, res_y)], fill="#1E293B", outline="#0F172A", width=2)
    # Fluid tank (translucent blue)
    res_pts = [(res_x, res_y), (res_x+95, res_y), (res_x+95, res_y+42), (res_x, res_y+42)]
    draw_marker_polygon(draw, res_pts, fill="#F0F9FF", outline="#1E293B", width=2.5)
    
    # Fluid level (dynamic)
    fluid_lvl_h = 28 - depression * 2
    fluid_pts = [(res_x+3, res_y+42-fluid_lvl_h), (res_x+92, res_y+42-fluid_lvl_h), (res_x+92, res_y+40), (res_x+3, res_y+40)]
    draw_marker_polygon(draw, fluid_pts, fill="#BAE6FD", outline=None)
    draw_marker_line(draw, [(res_x+3, res_y+42-fluid_lvl_h), (res_x+92, res_y+42-fluid_lvl_h)], "#0284C7", width=1.5)
    
    # Reservoir labels/markings
    draw_marker_line(draw, [(res_x+80, res_y+12), (res_x+90, res_y+12)], "#38BDF8", width=1.5)
    draw_marker_line(draw, [(res_x+80, res_y+26), (res_x+90, res_y+26)], "#38BDF8", width=1.5)
    
    # Mounting Flange
    draw_marker_polygon(draw, [(x, y-28), (x+12, y-28), (x+12, y+28), (x, y+28)], fill="#94A3B8", outline="#1E293B", width=2)
    
    # Cylinder Body (Cutaway)
    cyl_pts = [(x+12, y-21), (x+w_body, y-21), (x+w_body, y+21), (x+12, y+21)]
    draw_marker_polygon(draw, cyl_pts, fill="#F8FAFC", outline="#1E293B", width=2.5)
    
    # Hydraulic fluid inside cylinder (cyan fill)
    fluid_start_x = x + 35 + depression * 22
    if x + w_body > fluid_start_x:
        draw_marker_polygon(draw, [(fluid_start_x, y-18), (x+w_body-3, y-18), (x+w_body-3, y+18), (fluid_start_x, y+18)], fill="#E0F2FE", outline=None)
    
    # Internal dual pistons
    p_travel = depression * 22
    p1_x = x + 18 + p_travel
    p2_x = x + 65 + p_travel
    
    # Piston 1
    draw_marker_polygon(draw, [(p1_x, y-18), (p1_x+16, y-18), (p1_x+16, y+18), (p1_x, y+18)], fill="#64748B", outline="#1E293B", width=2)
    draw_marker_polygon(draw, [(p1_x+3, y-19), (p1_x+6, y-19), (p1_x+6, y+19), (p1_x+3, y+19)], fill="#0284C7") # Rubber seal
    
    # Return Spring 1
    draw_spring(draw, (p1_x+16, y), (p2_x, y), coils=5, width=12, color="#475569")
    
    # Piston 2
    draw_marker_polygon(draw, [(p2_x, y-18), (p2_x+16, y-18), (p2_x+16, y+18), (p2_x, y+18)], fill="#64748B", outline="#1E293B", width=2)
    draw_marker_polygon(draw, [(p2_x+3, y-19), (p2_x+6, y-19), (p2_x+6, y+19), (p2_x+3, y+19)], fill="#0284C7") # Seal 2
    
    # Return Spring 2
    draw_spring(draw, (p2_x+16, y), (x+w_body-6, y), coils=5, width=12, color="#475569")
    
    # Output port & Brake Line junction
    out_x = x + w_body - 12
    draw_marker_polygon(draw, [(out_x, y+18), (out_x+18, y+18), (out_x+18, y+32), (out_x, y+32)], fill="#334155", outline="#0F172A", width=2)
    
    return out_x + 9, y + 25

def draw_brake_caliper_and_rotor(draw, cx, cy, squeeze=0.0, angle_deg=0.0, brake_applied=False):
    # cx, cy: center of the rotor wheel hub
    r_rotor = 135
    
    # 1. Backing dust shield (mechanical boundary)
    draw_marker_arc(draw, (cx, cy), r_rotor + 10, 110, 310, "#CBD5E1", width=2)
    
    # 2. Ventilated Brake Rotor (3D Perspective/Isometric cutaway rim)
    # Rotor outer rim
    draw_marker_circle(draw, (cx, cy), r_rotor, fill="#F1F5F9", outline="#334155", width=3)
    draw_marker_circle(draw, (cx, cy), r_rotor - 24, fill="#E2E8F0", outline="#64748B", width=1.5)
    
    # Ventilated vanes inside rotor rim
    num_vanes = 28
    for i in range(num_vanes):
        v_ang = math.radians(i * (360 / num_vanes) + angle_deg)
        r1 = r_rotor - 24
        r2 = r_rotor - 4
        x1, y1 = cx + r1 * math.cos(v_ang), cy + r1 * math.sin(v_ang)
        x2, y2 = cx + r2 * math.cos(v_ang), cy + r2 * math.sin(v_ang)
        draw_marker_line(draw, [(x1, y1), (x2, y2)], "#94A3B8", width=1.5)
    
    # Rotor Hub & Wheel studs
    draw_marker_circle(draw, (cx, cy), 50, fill="#CBD5E1", outline="#334155", width=2)
    draw_marker_circle(draw, (cx, cy), 28, fill="#94A3B8", outline="#1E293B", width=1.5)
    # 5 Wheel Studs with nuts
    for s_idx in range(5):
        s_ang = math.radians(s_idx * 72 + angle_deg * 0.5)
        sx, sy = cx + 38 * math.cos(s_ang), cy + 38 * math.sin(s_ang)
        draw_marker_circle(draw, (sx, sy), 5.5, fill="#475569", outline="#0F172A", width=1.5)
        draw_marker_circle(draw, (sx, sy), 2.5, fill="#94A3B8")
    
    # Center axle nut
    draw_marker_circle(draw, (cx, cy), 12, fill="#475569", outline="#0F172A", width=2)
    
    # 3. Brake Caliper Assembly (Top-Left quadrant / straddling outer rotor edge)
    # Caliper sits around 190 to 240 degrees (top-left)
    # Caliper housing outline
    caliper_pts = [
        (cx - 150, cy - 80),
        (cx - 100, cy - 130),
        (cx - 60, cy - 120),
        (cx - 65, cy - 65),
        (cx - 95, cy - 45),
        (cx - 140, cy - 40)
    ]
    draw_marker_polygon(draw, caliper_pts, fill="#E2E8F0", outline="#1E293B", width=3)
    
    # Hydraulic cylinder cutaway inside caliper
    piston_x = cx - 110 - squeeze * 5
    piston_y = cy - 75
    # Cylinder bore
    draw_marker_polygon(draw, [(cx-142, piston_y-22), (cx-105, piston_y-22), (cx-105, piston_y+22), (cx-142, piston_y+22)], fill="#F8FAFC", outline="#334155", width=2)
    # Caliper piston (sliding)
    draw_marker_polygon(draw, [(piston_x-18, piston_y-18), (piston_x, piston_y-18), (piston_x, piston_y+18), (piston_x-18, piston_y+18)], fill="#64748B", outline="#1E293B", width=2)
    draw_marker_polygon(draw, [(piston_x-22, piston_y-19), (piston_x-17, piston_y-19), (piston_x-17, piston_y+19), (piston_x-22, piston_y+19)], fill="#0284C7") # Fluid seal
    
    # Fluid chamber behind piston
    if piston_x - 18 > cx - 140:
        draw_marker_polygon(draw, [(cx-140, piston_y-18), (piston_x-19, piston_y-18), (piston_x-19, piston_y+18), (cx-140, piston_y+18)], fill="#BAE6FD", outline=None)
    
    # Fluid inlet line fitting & bleeder screw
    draw_marker_polygon(draw, [(cx-135, cy-105), (cx-120, cy-115), (cx-128, cy-122), (cx-142, cy-112)], fill="#475569", outline="#0F172A", width=1.5)
    
    # 4. Brake Pads (Inner and Outer squeezing)
    # Friction material and steel backing plate
    pad_back_x = cx - 94 - squeeze * 3
    pad_fric_x = cx - 85 - squeeze * 2
    pad_pts_back = [(pad_back_x, cy-100), (pad_back_x+6, cy-98), (pad_back_x+6, cy-52), (pad_back_x, cy-50)]
    pad_pts_fric = [(pad_fric_x, cy-95), (pad_fric_x+8, cy-93), (pad_fric_x+8, cy-57), (pad_fric_x, cy-55)]
    
    # Draw steel backing plate (dark grey)
    draw_marker_polygon(draw, pad_pts_back, fill="#334155", outline="#0F172A", width=1.5)
    # Draw friction compound (reddish brown)
    draw_marker_polygon(draw, pad_pts_fric, fill="#B91C1C" if brake_applied else "#9A3412", outline="#451A03", width=1.5)
    
    # Outer pad (fixed side caliper bridge)
    opad_back_x = cx - 56 + squeeze * 1
    opad_fric_x = cx - 64 + squeeze * 1
    opad_pts_back = [(opad_back_x, cy-95), (opad_back_x+6, cy-93), (opad_back_x+6, cy-57), (opad_back_x, cy-55)]
    opad_pts_fric = [(opad_fric_x, cy-92), (opad_fric_x+8, cy-90), (opad_fric_x+8, cy-60), (opad_fric_x, cy-58)]
    draw_marker_polygon(draw, opad_pts_back, fill="#334155", outline="#0F172A", width=1.5)
    draw_marker_polygon(draw, opad_pts_fric, fill="#B91C1C" if brake_applied else "#9A3412", outline="#451A03", width=1.5)
    
    # 5. Friction Thermal Glow (if braking)
    if brake_applied and squeeze > 0.4:
        # Glow arc on rotor edge near pad contact
        glow_r = r_rotor
        for g_ang in range(195, 235, 3):
            ga = math.radians(g_ang)
            gx, gy = cx + glow_r * math.cos(ga), cy + glow_r * math.sin(ga)
            draw_marker_circle(draw, (gx, gy), 9 + squeeze * 4, fill="#F59E0B")
            draw_marker_circle(draw, (gx, gy), 5 + squeeze * 2, fill="#EF4444")
            draw_marker_circle(draw, (gx, gy), 2, fill="#FEF08A")
            
        # Wavy heat dissipation lines
        for offset_y in [-80, -65]:
            hx = cx - 120
            hy = cy + offset_y
            draw_marker_line(draw, [(hx, hy), (hx-15, hy-10), (hx-25, hy-8)], "#EF4444", width=1.5)
    
    return cx - 135, cy - 110

# --- GEARBOX / INVOLUTE GEARS ---

def draw_involute_gear(draw, cx, cy, num_teeth, pitch_r, angle_deg, color="#0284C7", fill_color="#E0F2FE", label_text=None):
    # Generates exact involute-style gear teeth
    addendum = pitch_r * (2.0 / num_teeth)
    dedendum = pitch_r * (2.2 / num_teeth)
    r_outer = pitch_r + addendum
    r_root = pitch_r - dedendum
    r_base = pitch_r * math.cos(math.radians(20)) # 20 degree pressure angle
    
    pts = []
    angle_step = 360.0 / num_teeth
    
    for i in range(num_teeth):
        base_ang = i * angle_step + angle_deg
        # 4 profile points per tooth: root -> pitch -> tip -> pitch -> root
        for step, rad_factor in [(0, r_root), (0.25, pitch_r), (0.45, r_outer), (0.55, r_outer), (0.75, pitch_r), (1.0, r_root)]:
            ang = math.radians(base_ang + step * angle_step)
            pts.append((cx + rad_factor * math.cos(ang), cy + rad_factor * math.sin(ang)))
            
    # Draw gear teeth outline & fill
    draw_marker_polygon(draw, pts, fill=fill_color, outline=color, width=2.5)
    
    # Inner rim & web holes (lightweight engineering gear)
    draw_marker_circle(draw, (cx, cy), pitch_r * 0.72, fill=None, outline=color, width=1.5)
    
    # 6 Web lightening cutouts
    num_holes = 6
    for h in range(num_holes):
        hang = math.radians(h * (360 / num_holes) + angle_deg)
        hx = cx + (pitch_r * 0.46) * math.cos(hang)
        hy = cy + (pitch_r * 0.46) * math.sin(hang)
        draw_marker_circle(draw, (hx, hy), pitch_r * 0.12, fill="#FFFFFF", outline=color, width=1.5)
        
    # Center Hub, Keyway & Shaft
    draw_marker_circle(draw, (cx, cy), 24, fill="#CBD5E1", outline="#1E293B", width=2)
    # Keyway cutout
    key_w, key_h = 6, 6
    draw_marker_polygon(draw, [(cx-key_w, cy-12), (cx+key_w, cy-12), (cx+key_w, cy-6), (cx-key_w, cy-6)], fill="#1E293B", outline="#0F172A", width=1.5)
    draw_marker_circle(draw, (cx, cy), 12, fill="#64748B", outline="#0F172A", width=2)
    
    # Rotation mark/dot
    m_ang = math.radians(angle_deg)
    mx = cx + (pitch_r * 0.65) * math.cos(m_ang)
    my = cy + (pitch_r * 0.65) * math.sin(m_ang)
    draw_marker_circle(draw, (mx, my), 5, fill="#EA580C")
    draw_marker_line(draw, [(cx, cy), (mx, my)], "#EA580C", width=1.5)
    
    if label_text:
        font = get_font(12, bold=True)
        draw.text(scale_pt((cx, cy + pitch_r + 20)), label_text, fill="#0F172A", font=font, anchor="mm")

# --- ELECTRIC CAR DRIVETRAIN ---

def draw_ev_battery_pack(draw, x, y, active=False):
    # Detailed battery pack with individual cells & high voltage busbars
    w, h = 240, 110
    draw_marker_polygon(draw, [(x, y), (x+w, y), (x+w, y+h), (x, y+h)], fill="#F8FAFC", outline="#1E293B", width=3)
    
    # Battery module rows (3 rows, 6 cells each)
    cell_w, cell_h = 24, 20
    for r in range(3):
        ry = y + 14 + r * 30
        for c in range(6):
            cx_pos = x + 18 + c * 35
            # Lithium ion cell outline
            draw_marker_polygon(draw, [(cx_pos, ry), (cx_pos+cell_w, ry), (cx_pos+cell_w, ry+cell_h), (cx_pos, ry+cell_h)], fill="#DCFCE7" if active else "#F1F5F9", outline="#166534", width=1.5)
            # Terminal cap
            draw_marker_polygon(draw, [(cx_pos+6, ry-3), (cx_pos+18, ry-3), (cx_pos+18, ry), (cx_pos+6, ry)], fill="#15803D", outline=None)
            # Small charging/energy glow dots if active
            if active:
                draw_marker_circle(draw, (cx_pos+12, ry+10), 3, fill="#22C55E")
    
    # Internal Busbars & Main Contactor
    draw_marker_line(draw, [(x+10, y+8), (x+w-10, y+8)], "#B91C1C", width=2.5) # Positive bus
    draw_marker_line(draw, [(x+10, y+h-8), (x+w-10, y+h-8)], "#1E3A8A", width=2.5) # Negative bus
    
    # High Voltage Junction Box on side
    box_pts = [(x+w-15, y+25), (x+w+20, y+25), (x+w+20, y+h-25), (x+w-15, y+h-25)]
    draw_marker_polygon(draw, box_pts, fill="#F1F5F9", outline="#0F172A", width=2)
    # Voltage symbol
    draw_marker_polygon(draw, [(x+w+2, y+45), (x+w+10, y+52), (x+w+5, y+54), (x+w+12, y+65), (x+w+4, y+65), (x+w, y+56)], fill="#EA580C")
    
    font = get_font(10, bold=True)
    draw.text(scale_pt((x + w/2, y + h - 14)), "400V LI-ION BATTERY PACK", fill="#0F172A", font=font, anchor="mm")

def draw_ev_motor_and_inverter(draw, x, y, rotation_deg=0.0, active=False):
    # Detailed inverter + 3-phase electric motor assembly
    
    # 1. Inverter / Controller (Top Box)
    inv_w, inv_h = 130, 60
    draw_marker_polygon(draw, [(x+10, y-65), (x+10+inv_w, y-65), (x+10+inv_w, y-5), (x+10, y-5)], fill="#F1F5F9", outline="#1E293B", width=2.5)
    # Heatsink cooling fins
    for fin_x in range(x+22, x+inv_w, 12):
        draw_marker_line(draw, [(fin_x, y-65), (fin_x, y-75)], "#64748B", width=2)
    draw_marker_line(draw, [(x+15, y-75), (x+inv_w+5, y-75)], "#64748B", width=2)
    
    # Internal capacitors and circuit symbols inside inverter
    draw_marker_polygon(draw, [(x+25, y-50), (x+65, y-20)], fill="#E2E8F0", outline="#475569", width=1.5)
    font_inv = get_font(9, bold=True)
    draw.text(scale_pt((x+75, y-35)), "INVERTER\n(DC -> 3-Phase AC)", fill="#0F172A", font=font_inv, anchor="mm")
    
    # 3-Phase cable conduit linking to motor
    for i, c_col in enumerate(["#DC2626", "#2563EB", "#059669"]):
        draw_marker_line(draw, [(x+45+i*14, y-5), (x+45+i*14, y+15)], c_col, width=3)
    
    # 2. Electric Motor (Cutaway Stator & Rotor)
    r_motor = 65
    m_cx, m_cy = x + 75, y + 65
    
    # Outer motor housing with cooling fins
    draw_marker_circle(draw, (m_cx, m_cy), r_motor + 6, fill="#E2E8F0", outline="#1E293B", width=2.5)
    for fin_ang in range(0, 360, 20):
        fa = math.radians(fin_ang)
        fx1 = m_cx + (r_motor+4) * math.cos(fa)
        fy1 = m_cy + (r_motor+4) * math.sin(fa)
        fx2 = m_cx + (r_motor+10) * math.cos(fa)
        fy2 = m_cy + (r_motor+10) * math.sin(fa)
        draw_marker_line(draw, [(fx1, fy1), (fx2, fy2)], "#94A3B8", width=1.5)
    
    # Stator (Copper coils / winding slots)
    draw_marker_circle(draw, (m_cx, m_cy), r_motor, fill="#F8FAFC", outline="#334155", width=2)
    num_coils = 16
    for i in range(num_coils):
        c_ang = math.radians(i * (360 / num_coils))
        r_inner = r_motor - 16
        r_outer = r_motor - 2
        cx1, cy1 = m_cx + r_inner * math.cos(c_ang), m_cy + r_inner * math.sin(c_ang)
        cx2, cy2 = m_cx + r_outer * math.cos(c_ang), m_cy + r_outer * math.sin(c_ang)
        # Copper coils
        draw_marker_line(draw, [(cx1, cy1), (cx2, cy2)], "#D97706" if active else "#B45309", width=4)
        if active:
            draw_marker_circle(draw, (cx1, cy1), 2.5, fill="#FBBF24")
            
    # Rotor (Permanent magnets / laminations)
    r_rotor = r_motor - 18
    draw_marker_circle(draw, (m_cx, m_cy), r_rotor, fill="#CBD5E1", outline="#1E293B", width=2)
    # Rotor magnetic poles (North / South alternates)
    num_poles = 8
    for p in range(num_poles):
        p_ang = math.radians(p * (360 / num_poles) + rotation_deg)
        p_color = "#DC2626" if p % 2 == 0 else "#2563EB"
        px1 = m_cx + (r_rotor-10) * math.cos(p_ang)
        py1 = m_cy + (r_rotor-10) * math.sin(p_ang)
        px2 = m_cx + (r_rotor-1) * math.cos(p_ang)
        py2 = m_cy + (r_rotor-1) * math.sin(p_ang)
        draw_marker_line(draw, [(px1, py1), (px2, py2)], p_color, width=5)
        
    # Motor Shaft
    draw_marker_circle(draw, (m_cx, m_cy), 14, fill="#64748B", outline="#0F172A", width=2)
    draw_marker_circle(draw, (m_cx, m_cy), 6, fill="#F1F5F9")
    # Keyway
    k_ang = math.radians(rotation_deg)
    kx = m_cx + 10 * math.cos(k_ang)
    ky = m_cy + 10 * math.sin(k_ang)
    draw_marker_line(draw, [(m_cx, m_cy), (kx, ky)], "#0F172A", width=2)
    
    font_m = get_font(10, bold=True)
    draw.text(scale_pt((m_cx, m_cy + r_motor + 24)), "3-PHASE AC TRACTION MOTOR", fill="#0F172A", font=font_m, anchor="mm")

# --- ANNOTATIONS, CALLOUTS, SUBTITLES & BRANDING ---

def draw_callout_box(draw, x, y, text, title=None, width=190, height=52, color="#0284C7", fill="#F0F9FF"):
    pts = [
        (x, y), (x + width, y),
        (x + width, y + height),
        (x, y + height)
    ]
    draw_marker_polygon(draw, pts, fill=fill, outline=color, width=2)
    
    cur_y = y + 7
    if title:
        font_t = get_font(11, bold=True)
        draw.text(scale_pt((x + 10, cur_y)), title, fill="#0F172A", font=font_t)
        cur_y += 15
        
    font_b = get_font(10, bold=False)
    lines = text.split('\n')
    for line in lines:
        draw.text(scale_pt((x + 10, cur_y)), line, fill="#334155", font=font_b)
        cur_y += 12

def draw_flow_pipe(draw, points, color="#38BDF8", width=12, particle_t=0.0, num_particles=6):
    # Smooth pipeline with moving fluid flow indicators
    draw_marker_line(draw, points, color, width=width, joint="curve")
    # Inner fluid core
    draw_marker_line(draw, points, "#E0F2FE", width=width - 5, joint="curve")
    
    # Flowing particles
    total_len = 0
    segments = []
    for i in range(len(points) - 1):
        p1, p2 = points[i], points[i+1]
        dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        segments.append((p1, p2, dist, total_len))
        total_len += dist
        
    for p_idx in range(num_particles):
        frac = ((p_idx / num_particles) + particle_t) % 1.0
        target_dist = frac * total_len
        
        # Find position along segment path
        for p1, p2, dist, start_dist in segments:
            if start_dist <= target_dist <= start_dist + dist:
                t_seg = (target_dist - start_dist) / dist
                px = p1[0] + t_seg * (p2[0] - p1[0])
                py = p1[1] + t_seg * (p2[1] - p1[1])
                draw_marker_circle(draw, (px, py), 3, fill="#0284C7")
                break

def draw_header_and_branding(draw, title_text, subtitle_text):
    # Top "D PHYSICS" Logo & Channel Branding
    logo_x, logo_y = 65, 55
    # Atom orbit emblem
    draw_marker_circle(draw, (logo_x, logo_y), 15, fill="#F8FAFC", outline="#2563EB", width=2)
    draw_marker_arc(draw, (logo_x, logo_y), 12, 0, 360, "#3B82F6", width=1.5)
    draw_marker_circle(draw, (logo_x, logo_y), 4, fill="#EA580C")
    
    font_logo = get_font(13, bold=True)
    draw.text(scale_pt((logo_x + 24, logo_y - 8)), "D PHYSICS", fill="#1E3A8A", font=font_logo)
    draw_marker_line(draw, [(logo_x - 20, logo_y + 24), (logo_x + 130, logo_y + 24)], "#CBD5E1", width=1)
    
    # Episode / Topic Title
    font_title = get_font(21, bold=True)
    draw.text(scale_pt((540, 105)), title_text, fill="#0F172A", font=font_title, anchor="mm")
    
    font_sub = get_font(12, bold=False)
    draw.text(scale_pt((540, 132)), subtitle_text, fill="#475569", font=font_sub, anchor="mm")
    
    # Horizontal separator
    draw_marker_line(draw, [(60, 150), (1020, 150)], "#94A3B8", width=1.5)

def draw_subtitles_and_footer(draw, text_line):
    # Safe area subtitle box at bottom
    box_y = 1680
    box_h = 100
    sub_box_pts = [(70, box_y), (1010, box_y), (1010, box_y + box_h), (70, box_y + box_h)]
    draw_marker_polygon(draw, sub_box_pts, fill="#F8FAFC", outline="#94A3B8", width=2)
    
    font_sub = get_font(13, bold=True)
    words = text_line.split()
    lines = []
    curr = []
    for w in words:
        curr.append(w)
        if len(" ".join(curr)) > 52:
            lines.append(" ".join(curr[:-1]))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
        
    for i, line in enumerate(lines[:2]):
        y_pos = box_y + 24 + i * 26
        draw.text(scale_pt((540, y_pos)), line, fill="#0F172A", font=font_sub, anchor="mm")
        
    # Channel Footer
    font_foot = get_font(11, bold=True)
    draw.text(scale_pt((540, 1820)), "D PHYSICS  |  FOLLOW FOR MORE 🔔", fill="#1E3A8A", font=font_foot, anchor="mm")
