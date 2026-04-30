#!/usr/bin/env python3
"""
Setup and initialization script for Handwritten Digit Recognizer.
Handles environment setup, dependency installation, and model training.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def print_step(step_num, text):
    """Print numbered step."""
    print(f"📍 Step {step_num}: {text}")


def run_command(cmd, description):
    """
    Run shell command and handle errors.
    
    Args:
        cmd: Command to run
        description: Description of what's being done
    """
    print(f"   Running: {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"   ✅ Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error: {e.stderr}")
        return False


def check_python():
    """Check Python version."""
    print_step(1, "Checking Python version")
    
    version = sys.version_info
    print(f"   Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("   ❌ Python 3.8+ is required")
        return False
    
    print("   ✅ Python version OK")
    return True


def create_venv():
    """Create virtual environment."""
    print_step(2, "Creating virtual environment")
    
    venv_path = "venv"
    
    if os.path.exists(venv_path):
        print(f"   ℹ️  Virtual environment already exists at {venv_path}")
        return True
    
    if run_command(f"{sys.executable} -m venv {venv_path}", "Creating venv"):
        print(f"   ✅ Virtual environment created at {venv_path}")
        return True
    
    return False


def get_activate_command():
    """Get command to activate venv based on OS."""
    if platform.system() == "Windows":
        return "venv\\Scripts\\activate"
    else:
        return "source venv/bin/activate"


def install_dependencies():
    """Install Python dependencies."""
    print_step(3, "Installing dependencies")
    
    if run_command(f"{sys.executable} -m pip install --upgrade pip", "Updating pip"):
        print("   ✅ pip updated")
    
    if run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing packages"):
        print("   ✅ Dependencies installed")
        return True
    
    return False


def train_model():
    """Train the model."""
    print_step(4, "Training model")
    
    model_path = Path("model/model.h5")
    
    if model_path.exists():
        print(f"   ℹ️  Model already exists at {model_path}")
        response = input("   Retrain? (y/n): ").strip().lower()
        if response != 'y':
            print("   ✅ Skipping training")
            return True
    
    # Change to model directory to run training
    original_cwd = os.getcwd()
    os.chdir("model")
    
    try:
        print("   Training model... (this may take 2-5 minutes)")
        result = subprocess.run([sys.executable, "train.py"], capture_output=False)
        os.chdir(original_cwd)
        
        if result.returncode == 0 and model_path.exists():
            print("   ✅ Model trained successfully")
            return True
        else:
            print("   ❌ Model training failed")
            return False
    except Exception as e:
        os.chdir(original_cwd)
        print(f"   ❌ Error: {e}")
        return False


def display_next_steps():
    """Display next steps."""
    print_header("✅ Setup Complete!")
    
    print("\n📚 Next Steps:\n")
    
    if platform.system() == "Windows":
        activate_cmd = "venv\\Scripts\\activate"
    else:
        activate_cmd = "source venv/bin/activate"
    
    print(f"1. Activate virtual environment:")
    print(f"   {activate_cmd}")
    print()
    print(f"2. Run the backend server:")
    print(f"   python -m uvicorn backend.main:app --reload")
    print()
    print(f"3. Open browser and go to:")
    print(f"   http://localhost:8000/static/")
    print()
    print(f"Or view API documentation:")
    print(f"   http://localhost:8000/docs")
    print()
    
    print("📖 Full setup guide: see README.md\n")


def main():
    """Main setup routine."""
    print_header("🚀 Handwritten Digit Recognizer - Setup")
    
    steps = [
        ("Python version check", check_python),
        ("Virtual environment", create_venv),
        ("Dependencies", install_dependencies),
        ("Model training", train_model),
    ]
    
    for i, (description, func) in enumerate(steps, 1):
        if not func():
            print_header(f"❌ Setup failed at step {i}: {description}")
            print("Please fix the error and try again.")
            sys.exit(1)
    
    display_next_steps()
    
    print("\n" + "=" * 60)
    print("  For help, see README.md or run: python -m pydoc setup")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
