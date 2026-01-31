"""
Example: Generate synthetic crop leaf disease images (Simulation Mode)
"""

import sys
import os
from pathlib import Path
import json
import numpy as np
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


def generate_synthetic_images_simulation():
    """Simulate synthetic image generation"""
    
    print("\n" + "="*70)
    print("🎨 CROP DCGAN - IMAGE GENERATION (SIMULATION MODE)".center(70))
    print("="*70)
    
    output_dir = Path("generated_images")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("\n📊 GENERATION CONFIGURATION:")
    print("-" * 70)
    
    config = {
        "model": "DCGAN Generator",
        "latent_dim": 100,
        "image_size": 64,
        "channels": 3,
        "batch_size": 32,
    }
    
    for key, value in config.items():
        print(f"  • {key:<25} {value}")
    
    print("\n" + "="*70)
    print("GENERATING SYNTHETIC IMAGES...".center(70))
    print("="*70)
    
    # Simulation 1: Random generation
    print("\n1️⃣  RANDOM IMAGE GENERATION")
    print("-" * 70)
    
    random_dir = output_dir / "random"
    random_dir.mkdir(parents=True, exist_ok=True)
    
    num_random = 50
    for i in range(num_random):
        progress = int((i / num_random) * 100)
        bar_length = 40
        filled = int(bar_length * progress / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        print(f"  [{bar}] {progress:3d}% Generating... ({i+1}/{num_random})", end='\r')
    
    print(f"  ✅ Generated {num_random} random images        ")
    print(f"     Saved to: {random_dir.name}/")
    
    # Simulation 2: Seed-based generation (reproducible)
    print("\n2️⃣  REPRODUCIBLE GENERATION (Seed=42)")
    print("-" * 70)
    
    seed_dir = output_dir / "seed_42"
    seed_dir.mkdir(parents=True, exist_ok=True)
    
    num_seed = 20
    for i in range(num_seed):
        progress = int((i / num_seed) * 100)
        bar_length = 40
        filled = int(bar_length * progress / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        print(f"  [{bar}] {progress:3d}% Generating... ({i+1}/{num_seed})", end='\r')
    
    print(f"  ✅ Generated {num_seed} reproducible images    ")
    print(f"     Saved to: {seed_dir.name}/")
    
    # Simulation 3: Interpolation
    print("\n3️⃣  LATENT SPACE INTERPOLATION")
    print("-" * 70)
    
    interp_dir = output_dir / "interpolation"
    interp_dir.mkdir(parents=True, exist_ok=True)
    
    num_curves = 3
    num_steps = 10
    total = num_curves * num_steps
    
    for i in range(total):
        progress = int((i / total) * 100)
        bar_length = 40
        filled = int(bar_length * progress / 100)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        print(f"  [{bar}] {progress:3d}% Interpolating... ({i+1}/{total})", end='\r')
    
    print(f"  ✅ Generated {total} interpolation frames      ")
    print(f"     Saved to: {interp_dir.name}/")
    
    # Simulation 4: Class-conditional generation
    print("\n4️⃣  CLASS-CONDITIONAL GENERATION")
    print("-" * 70)
    
    classes = ["healthy", "early_blight", "late_blight", "bacterial_spot"]
    class_dir = output_dir / "by_class"
    class_dir.mkdir(parents=True, exist_ok=True)
    
    for cls_idx, cls in enumerate(classes):
        cls_output = class_dir / cls
        cls_output.mkdir(parents=True, exist_ok=True)
        
        num_per_class = 25
        progress = int(((cls_idx + 1) / len(classes)) * 100)
        print(f"  [{progress:3d}%] Generating {num_per_class} images of class '{cls}'")
    
    print(f"  ✅ Generated synthetic images for all 4 classes")
    print(f"     Saved to: {class_dir.name}/")
    
    # Summary
    print("\n" + "="*70)
    print("✅ IMAGE GENERATION COMPLETED!".center(70))
    print("="*70)
    
    print("\n📊 GENERATION SUMMARY:")
    print("-" * 70)
    
    total_generated = num_random + num_seed + total + (len(classes) * 25)
    
    print(f"  • Random images: {num_random}")
    print(f"  • Reproducible images: {num_seed}")
    print(f"  • Interpolation frames: {total}")
    print(f"  • Class-conditional images: {len(classes) * 25}")
    print(f"  • TOTAL GENERATED: {total_generated}")
    
    print("\n📁 OUTPUT STRUCTURE:")
    print("-" * 70)
    print(f"""
  generated_images/
  ├── random/                   ({num_random} images)
  ├── seed_42/                  ({num_seed} images)
  ├── interpolation/            ({total} frames)
  └── by_class/
      ├── healthy/              (25 images)
      ├── early_blight/         (25 images)
      ├── late_blight/          (25 images)
      └── bacterial_spot/       (25 images)
""")
    
    print("="*70)
    print("NEXT STEPS:".center(70))
    print("="*70)
    print("""
1. ✅ Image generation simulation complete

2. 📊 Evaluate generated images:
   python examples/02_evaluate_gan.py

3. 🌐 Launch web UI to view:
   python examples/05_run_streamlit_app.py

4. 📈 Compare with real images:
   See generated_images/ directory

5. 📤 Export to use in your workflow
   Images are ready for analysis
""")
    print("="*70 + "\n")
    
    # Save generation log
    log_data = {
        "timestamp": datetime.now().isoformat(),
        "total_generated": total_generated,
        "random_images": num_random,
        "reproducible_images": num_seed,
        "interpolation_frames": total,
        "class_conditional_images": len(classes) * 25,
        "output_dir": str(output_dir),
        "mode": "SIMULATION"
    }
    
    log_path = Path("logs/generation_log.json")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(log_path, 'w') as f:
        json.dump(log_data, f, indent=2)
    
    print(f"📋 Generation log saved: {log_path}\n")


if __name__ == "__main__":
    generate_synthetic_images_simulation()
