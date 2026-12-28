# scenes.py
import math
import os
from PIL import Image, ImageDraw
import parts

CANVAS_W, CANVAS_H = 1080, 1920
SCALE = parts.SCALE

def create_blank_whiteboard():
    # Supersampled canvas with dry-erase whiteboard grid
    img = Image.new("RGB", (CANVAS_W * SCALE, CANVAS_H * SCALE), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    # Faint whiteboard grid
    grid_spacing = 40 * SCALE
    for x in range(0, CANVAS_W * SCALE, grid_spacing):
        draw.line([(x, 0), (x, CANVAS_H * SCALE)], fill="#F1F5F9", width=1)
    for y in range(0, CANVAS_H * SCALE, grid_spacing):
        draw.line([(0, y), (CANVAS_W * SCALE, y)], fill="#F1F5F9", width=1)
        
    return img, draw

def render_scene_frame(scene_name, progress, text_narrative):
    # progress: 0.0 to 1.0 within scene
    img, draw = create_blank_whiteboard()
    
    if scene_name == "brakes_intro":
        parts.draw_header_and_branding(draw, "HOW CAR BRAKES WORK", "Hydraulic Disc Brake System")
        
        # Draw full mechanical layout
        # Pedal -> Master Cylinder -> Brake Line -> Caliper & Rotor
        parts.draw_pedal_assembly(draw, 140, 520, depression=0.0)
        parts.draw_master_cylinder(draw, 240, 560, depression=0.0)
        
        pipe_pts = [(400, 585), (510, 585), (510, 800), (620, 800)]
        parts.draw_flow_pipe(draw, pipe_pts, color="#38BDF8", width=10, particle_t=progress, num_particles=4)
        
        parts.draw_brake_caliper_and_rotor(draw, 740, 840, squeeze=0.0, angle_deg=progress*120, brake_applied=False)
        
        # Callouts
        parts.draw_callout_box(draw, 100, 720, "Foot pedal amplifies\nyour physical force", "1. PEDAL PRESS", width=180, height=52)
        parts.draw_callout_box(draw, 260, 420, "Converts pedal push\ninto fluid pressure", "2. MASTER CYLINDER", width=180, height=52)
        parts.draw_callout_box(draw, 640, 620, "Piston squeezes pads\nagainst spinning disc", "3. CALIPER & ROTOR", width=190, height=52)
        
        # Big intro question graphic
        font_badge = parts.get_font(13, bold=True)
        draw.text(parts.scale_pt((540, 240)), "HOW DOES A 1.5-TON CAR STOP INSTANTLY?", fill="#B91C1C", font=font_badge, anchor="mm")
        
    elif scene_name == "brakes_pedal":
        parts.draw_header_and_branding(draw, "HOW CAR BRAKES WORK", "Step 1: Mechanical Advantage")
        
        pedal_dep = math.sin(progress * math.pi * 0.5)
        lp_x, lp_y, rod_x = parts.draw_pedal_assembly(draw, 220, 420, depression=pedal_dep)
        
        # Force vector arrows
        f_len = int(20 + pedal_dep * 25)
        parts.draw_marker_line(draw, [(120, 520), (120+f_len, 520+f_len)], "#EA580C", width=4)
        parts.draw_marker_line(draw, [(120+f_len-8, 520+f_len), (120+f_len, 520+f_len), (120+f_len, 520+f_len-8)], "#EA580C", width=3)
        
        font_f = parts.get_font(11, bold=True)
        draw.text(parts.scale_pt((100, 480)), "FOOT FORCE", fill="#EA580C", font=font_f)
        
        # Callout explaining mechanical leverage
        parts.draw_callout_box(draw, 440, 520, "The long lever arm\nmultiplies human foot force\nby roughly 4 to 5 times.", "PEDAL LEVERAGE", width=220, height=62)
        
        # Draw Master Cylinder on right to show linkage
        parts.draw_master_cylinder(draw, rod_x - 12, 460, depression=pedal_dep)
        
    elif scene_name == "brakes_fluid":
        parts.draw_header_and_branding(draw, "HOW CAR BRAKES WORK", "Step 2: Hydraulic Transmission")
        
        pedal_dep = 0.7 + 0.3 * math.sin(progress * math.pi)
        parts.draw_master_cylinder(draw, 140, 450, depression=pedal_dep)
        
        pipe_pts = [(300, 475), (440, 475), (440, 780), (620, 780)]
        parts.draw_flow_pipe(draw, pipe_pts, color="#0284C7", width=12, particle_t=progress*2.0, num_particles=8)
        
        parts.draw_callout_box(draw, 340, 360, "Brake fluid is INCOMPRESSIBLE.\nPressure spreads equally through\nthe entire liquid instantly.", "HYDRAULIC PRESSURE", width=240, height=62)
        
        # Zoomed indicator of fluid flow
        parts.draw_callout_box(draw, 490, 600, "Pressure: ~1,000 PSI", "FLUID LINE", width=160, height=45)
        
    elif scene_name == "brakes_caliper":
        parts.draw_header_and_branding(draw, "HOW CAR BRAKES WORK", "Step 3: Friction & Squeeze")
        
        squeeze_val = 0.5 + 0.5 * math.sin(progress * math.pi * 0.5)
        parts.draw_brake_caliper_and_rotor(draw, 540, 750, squeeze=squeeze_val, angle_deg=progress*60, brake_applied=True)
        
        parts.draw_callout_box(draw, 120, 520, "Piston pushes inner pad.\nCaliper pulls outer pad.\nBoth squeeze the rotor.", "CALIPER SQUEEZE", width=200, height=62)
        parts.draw_callout_box(draw, 120, 640, "Kinetic Energy -> Heat\nTemperatures hit 300°C+", "FRICTION HEAT", width=200, height=62, color="#DC2626", fill="#FEF2F2")
        
    elif scene_name == "brakes_summary":
        parts.draw_header_and_branding(draw, "HOW CAR BRAKES WORK", "The Complete System")
        
        # Recap layout with step badges
        parts.draw_pedal_assembly(draw, 140, 420, depression=0.8)
        parts.draw_master_cylinder(draw, 240, 460, depression=0.8)
        
        pipe_pts = [(400, 485), (510, 485), (510, 740), (620, 740)]
        parts.draw_flow_pipe(draw, pipe_pts, color="#0284C7", width=10, particle_t=progress, num_particles=5)
        
        parts.draw_brake_caliper_and_rotor(draw, 750, 780, squeeze=0.8, angle_deg=progress*40, brake_applied=True)
        
        # Step Badges
        b1_pts = [(120, 620), (220, 620), (220, 665), (120, 665)]
        parts.draw_marker_polygon(draw, b1_pts, fill="#0284C7", outline="#0F172A", width=2)
        font_b = parts.get_font(10, bold=True)
        draw.text(parts.scale_pt((170, 642)), "1. PEDAL", fill="#FFFFFF", font=font_b, anchor="mm")
        
        b2_pts = [(380, 620), (480, 620), (480, 665), (380, 665)]
        parts.draw_marker_polygon(draw, b2_pts, fill="#0284C7", outline="#0F172A", width=2)
        draw.text(parts.scale_pt((430, 642)), "2. FLUID", fill="#FFFFFF", font=font_b, anchor="mm")
        
        b3_pts = [(660, 620), (760, 620), (760, 665), (660, 665)]
        parts.draw_marker_polygon(draw, b3_pts, fill="#0284C7", outline="#0F172A", width=2)
        draw.text(parts.scale_pt((710, 642)), "3. PADS", fill="#FFFFFF", font=font_b, anchor="mm")
        
    parts.draw_subtitles_and_footer(draw, text_narrative)
    
    # Downsample LANCZOS to exact output 1080x1920
    final_img = img.resize((CANVAS_W, CANVAS_H), Image.Resampling.LANCZOS)
    return final_img
