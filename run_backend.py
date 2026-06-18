import subprocess
import sys
import os
from pathlib import Path

def setup():
    print("=" * 50)
    print("   LinkMind AI - Complete Setup")
    print("=" * 50)
    print()

    base_dir = Path(__file__).parent
    
    print("[1/5] Installing Backend Dependencies...")
    os.chdir(base_dir / "backend")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    
    print("\n[2/5] Installing Frontend Dependencies...")
    os.chdir(base_dir / "frontend")
    subprocess.run([sys.executable, "-m", "pip", "install", "npm"], check=False)
    subprocess.run(["npm", "install"], check=True)
    
    print("\n[3/5] Creating directories...")
    (base_dir / "models").mkdir(exist_ok=True)
    (base_dir / "data").mkdir(exist_ok=True)
    
    print("\n[4/5] Model Download Info...")
    print("   Models will download automatically on first run:")
    print("   - Gemma 3B IT Q4_K_M (~2.5GB)")
    print("   - TinyLlama 1.1B Q4_K_M (~700MB)")
    
    print("\n[5/5] Setup Complete!")
    print()
    print("=" * 50)
    print("   NEXT STEPS")
    print("=" * 50)
    print()
    print("1. Start Backend (Terminal 1):")
    print("   cd backend")
    print("   python main.py")
    print()
    print("2. Start Frontend (Terminal 2):")
    print("   cd frontend")
    print("   npm run dev")
    print()
    print("3. Open http://localhost:5173")
    print()
    print("4. Setup LinkedIn:")
    print("   - Create app at linkedin.com/developers/apps")
    print("   - Add redirect URL: http://localhost:5173/callback")
    print("   - Get Client ID & Secret")
    print("   - Enter in app sidebar")
    print()

if __name__ == "__main__":
    setup()