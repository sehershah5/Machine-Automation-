# explainer.py
import os
import sys
import math
import subprocess
from PIL import Image
import scenes

def run_pipeline():
    print("Starting D Physics Video Explainer Pipeline...")
    output_dir = "output_explainer"
    os.makedirs(output_dir, exist_ok=True)
    
    # Scene script sequence for "HOW CAR BRAKES WORK" (45-50 seconds)
    script_scenes = [
        {
            "id": "brakes_intro",
            "duration": 8.0,
            "text": "When you press your car's brake pedal, how does a heavy vehicle stop almost instantly?"
        },
        {
            "id": "brakes_pedal",
            "duration": 9.0,
            "text": "Step one: mechanical leverage. The brake pedal acts as a lever multiplying your foot force by five times."
        },
        {
            "id": "brakes_fluid",
            "duration": 10.0,
            "text": "Step two: hydraulic pressure. The pushrod forces pistons in the master cylinder, driving incompressible fluid through the brake lines."
        },
        {
            "id": "brakes_caliper",
            "duration": 10.0,
            "text": "Step three: friction. High-pressure fluid forces caliper pistons to squeeze tough brake pads tightly against the spinning steel rotor."
        },
        {
            "id": "brakes_summary",
            "duration": 8.0,
            "text": "Press, multiply, fluid push, pad squeeze. That's how car brakes turn kinetic motion into heat to stop you safely! Follow D Physics for more."
        }
    ]
    
    fps = 30
    frame_idx = 0
    
    # Render all frames
    for s_idx, scene in enumerate(script_scenes):
        s_id = scene["id"]
        dur = scene["duration"]
        narrative = scene["text"]
        num_frames = int(dur * fps)
        
        print(f"Rendering scene {s_idx + 1}/{len(script_scenes)}: {s_id} ({num_frames} frames)...")
        for f in range(num_frames):
            prog = f / float(num_frames)
            img = scenes.render_scene_frame(s_id, prog, narrative)
            
            frame_path = f"{output_dir}/frame_{frame_idx:05d}.png"
            img.save(frame_path)
            frame_idx += 1
            
    # Compile video using FFmpeg
    video_out = f"{output_dir}/car_brakes_explainer.mp4"
    ffmpeg_cmd = [
        "ffmpeg", "-y",
        "-framerate", str(fps),
        "-i", f"{output_dir}/frame_%05d.png",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        video_out
    ]
    
    print("Compiling video with FFmpeg...")
    subprocess.run(ffmpeg_cmd, check=True)
    print(f"Video generated successfully: {video_out}")
    
    # Cleanup frames
    for f in range(frame_idx):
        try:
            os.remove(f"{output_dir}/frame_{f:05d}.png")
        except:
            pass

if __name__ == "__main__":
    run_pipeline()
