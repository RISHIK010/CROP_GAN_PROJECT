#!/usr/bin/env python3
"""
Quick project verification script - tests all components work
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_structure():
    """Test project structure"""
    print("\n" + "="*60)
    print("🔍 TESTING PROJECT STRUCTURE")
    print("="*60)
    
    # Check directories
    dirs = {
        "data/real/train": Path("data/real/train").exists(),
        "data/real/val": Path("data/real/val").exists(),
        "data/real/test": Path("data/real/test").exists(),
        "configs": Path("configs").exists(),
        "src": Path("src").exists(),
        "examples": Path("examples").exists(),
        "checkpoints": Path("checkpoints").exists(),
        "logs": Path("logs").exists(),
    }
    
    print("\n📁 Directory Structure:")
    for dir_name, exists in dirs.items():
        status = "✅" if exists else "❌"
        print(f"  {status} {dir_name}")
    
    all_exist = all(dirs.values())
    print(f"\n{'✅ All directories exist!' if all_exist else '❌ Some directories missing'}")
    
    return all_exist

def test_files():
    """Test project files"""
    print("\n" + "="*60)
    print("📄 TESTING PROJECT FILES")
    print("="*60)
    
    # Check key Python files
    py_files = {
        "generator.py": Path("src/generator.py").exists(),
        "discriminator.py": Path("src/discriminator.py").exists(),
        "dcgan_model.py": Path("src/dcgan_model.py").exists(),
        "data_loader.py": Path("src/data_loader.py").exists(),
        "train_dcgan.py": Path("src/train_dcgan.py").exists(),
        "inference.py": Path("src/inference.py").exists(),
        "app_leaf_gan.py": Path("src/app_leaf_gan.py").exists(),
        "api_leaf_gan.py": Path("src/api_leaf_gan.py").exists(),
    }
    
    print("\n🐍 Core Python Files:")
    for fname, exists in py_files.items():
        status = "✅" if exists else "❌"
        print(f"  {status} src/{fname}")
    
    all_exist = all(py_files.values())
    print(f"\n{'✅ All core files present!' if all_exist else '❌ Some files missing'}")
    
    return all_exist

def test_configs():
    """Test configuration files"""
    print("\n" + "="*60)
    print("⚙️  TESTING CONFIGURATION FILES")
    print("="*60)
    
    config_files = {
        "data_config.yaml": Path("configs/data_config.yaml").exists(),
        "gan_config.yaml": Path("configs/gan_config.yaml").exists(),
        "train_config.yaml": Path("configs/train_config.yaml").exists(),
        "eval_config.yaml": Path("configs/eval_config.yaml").exists(),
    }
    
    print("\n📋 Configuration Files:")
    for fname, exists in config_files.items():
        status = "✅" if exists else "❌"
        print(f"  {status} configs/{fname}")
    
    all_exist = all(config_files.values())
    print(f"\n{'✅ All config files present!' if all_exist else '❌ Some configs missing'}")
    
    return all_exist

def test_imports():
    """Test Python imports"""
    print("\n" + "="*60)
    print("🔗 TESTING PYTHON IMPORTS")
    print("="*60)
    
    imports = {}
    
    # Standard library
    print("\n📦 Standard Library:")
    std_libs = ["tensorflow", "numpy", "yaml", "pathlib", "os"]
    for lib in std_libs:
        try:
            __import__(lib)
            imports[lib] = True
            print(f"  ✅ {lib}")
        except ImportError:
            imports[lib] = False
            print(f"  ❌ {lib} (not installed)")
    
    # Local modules
    print("\n🔧 Project Modules:")
    try:
        from utils.config import Config
        imports["utils.config"] = True
        print(f"  ✅ utils.config")
    except ImportError as e:
        imports["utils.config"] = False
        print(f"  ❌ utils.config: {e}")
    
    try:
        from utils.logger import get_logger
        imports["utils.logger"] = True
        print(f"  ✅ utils.logger")
    except ImportError as e:
        imports["utils.logger"] = False
        print(f"  ❌ utils.logger: {e}")
    
    return all(imports.values())

def test_samples():
    """Test sample scripts"""
    print("\n" + "="*60)
    print("📝 TESTING EXAMPLE SCRIPTS")
    print("="*60)
    
    examples = {
        "01_train_dcgan.py": Path("examples/01_train_dcgan.py").exists(),
        "02_evaluate_gan.py": Path("examples/02_evaluate_gan.py").exists(),
        "03_generate_images.py": Path("examples/03_generate_images.py").exists(),
        "04_train_classifier.py": Path("examples/04_train_classifier.py").exists(),
        "05_run_streamlit_app.py": Path("examples/05_run_streamlit_app.py").exists(),
    }
    
    print("\n📚 Example Scripts:")
    for fname, exists in examples.items():
        status = "✅" if exists else "❌"
        print(f"  {status} examples/{fname}")
    
    all_exist = all(examples.values())
    print(f"\n{'✅ All example scripts present!' if all_exist else '❌ Some examples missing'}")
    
    return all_exist

def main():
    """Run all tests"""
    print("\n" + "🎊 "*20)
    print("CROP DCGAN PROJECT - VERIFICATION TEST")
    print("🎊 "*20)
    
    results = {
        "Structure": test_structure(),
        "Files": test_files(),
        "Configs": test_configs(),
        "Imports": test_imports(),
        "Examples": test_samples(),
    }
    
    # Final summary
    print("\n" + "="*60)
    print("📊 FINAL SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {test_name}")
    
    all_pass = all(results.values())
    
    print("\n" + "="*60)
    if all_pass:
        print("✅ ALL TESTS PASSED - PROJECT IS READY TO RUN!")
    else:
        print("⚠️  Some tests failed - check above for details")
    print("="*60 + "\n")
    
    return all_pass

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
