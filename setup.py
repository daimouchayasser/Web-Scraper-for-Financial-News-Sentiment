"""
Setup script for the Financial News Sentiment Analysis Pipeline.
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"Running: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        if e.stdout:
            print(f"  stdout: {e.stdout}")
        if e.stderr:
            print(f"  stderr: {e.stderr}")
        return False

def main():
    """Setup the project environment."""
    print("Financial News Sentiment Analysis Pipeline - Setup")
    print("=" * 60)
    
    # Check if Python 3 is available
    if sys.version_info < (3, 8):
        print("✗ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✓ Python {sys.version.split()[0]} detected")
    
    # Create virtual environment
    if not os.path.exists("venv"):
        if not run_command("python3 -m venv venv", "Creating virtual environment"):
            sys.exit(1)
    else:
        print("✓ Virtual environment already exists")
    
    # Activate virtual environment and install dependencies
    pip_command = "source venv/bin/activate && pip install -r requirements.txt"
    if not run_command(pip_command, "Installing dependencies"):
        print("Try running manually:")
        print("  source venv/bin/activate")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    
    # Test the installation
    test_command = "source venv/bin/activate && python3 test_pipeline.py"
    if run_command(test_command, "Testing installation"):
        print("\n" + "=" * 60)
        print("✓ Setup completed successfully!")
        print("\nTo get started:")
        print("1. Activate the virtual environment:")
        print("   source venv/bin/activate")
        print("\n2. Run the pipeline:")
        print("   python3 main.py")
        print("\n3. View help:")
        print("   python3 main.py --help")
        print("\n4. See example usage:")
        print("   python3 example_usage.py")
    else:
        print("\n" + "=" * 60)
        print("⚠ Setup completed but tests failed")
        print("You may need to check the error messages above")

if __name__ == "__main__":
    main()
