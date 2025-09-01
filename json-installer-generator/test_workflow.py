#!/usr/bin/env python3
"""
Test script for the complete JSON installer generator workflow
"""

import os
import sys
import json
import tempfile
import subprocess
from pathlib import Path

def test_schema_validation():
    """Test configuration schema validation"""
    print("🧪 Testing schema validation...")
    
    # Test valid configuration
    try:
        from json_installer_generator import JSONInstallerGenerator
        generator = JSONInstallerGenerator("example_config.json")
        print("✅ Valid configuration loaded successfully")
    except Exception as e:
        print(f"❌ Failed to load valid configuration: {e}")
        return False
    
    # Test invalid configuration (missing required fields)
    invalid_config = {
        "name": "Test",
        "description": "Test description"
        # Missing required 'server' and 'deployment' fields
    }
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(invalid_config, f)
            temp_file = f.name
        
        try:
            generator = JSONInstallerGenerator(temp_file)
            # Should fail when trying to access missing required fields
            generator._generate_deeplink()  # This should trigger the error
            print("❌ Invalid configuration should have failed validation")
            return False
        except (KeyError, ValueError, TypeError):
            print("✅ Invalid configuration properly rejected")
        except Exception as e:
            print(f"✅ Invalid configuration properly rejected (with error: {e})")
        finally:
            os.unlink(temp_file)
            
    except Exception as e:
        print(f"❌ Error testing invalid configuration: {e}")
        return False
    
    return True

def test_installer_generation():
    """Test HTML installer generation"""
    print("\n🧪 Testing installer generation...")
    
    try:
        from json_installer_generator import JSONInstallerGenerator
        
        # Generate installer
        generator = JSONInstallerGenerator("example_config.json")
        
        with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as f:
            output_path = f.name
        
        try:
            result_path = generator.generate_installer(output_path)
            
            # Check if file was created
            if not os.path.exists(result_path):
                print("❌ Installer file was not created")
                return False
            
            # Check file content
            with open(result_path) as f:
                content = f.read()
            
            if len(content) < 1000:  # Should be a substantial HTML file
                print("❌ Generated installer seems too small")
                return False
            
            if "lmstudio://add_mcp" not in content:
                print("❌ Deeplink not found in installer")
                return False
            
            if "LM Studio Concurrent MCP" not in content:
                print("❌ Server name not found in installer")
                return False
            
            print(f"✅ Installer generated successfully ({len(content)} chars)")
            print(f"📄 Output: {result_path}")
            
            return True
            
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
                
    except Exception as e:
        print(f"❌ Error generating installer: {e}")
        return False

def test_deeplink_generation():
    """Test LM Studio deeplink generation"""
    print("\n🧪 Testing deeplink generation...")
    
    try:
        from json_installer_generator import JSONInstallerGenerator
        
        generator = JSONInstallerGenerator("example_config.json")
        deeplink = generator._generate_deeplink()
        
        if not deeplink.startswith("lmstudio://add_mcp"):
            print(f"❌ Invalid deeplink format: {deeplink}")
            return False
        
        if "name=" not in deeplink or "config=" not in deeplink:
            print(f"❌ Missing parameters in deeplink: {deeplink}")
            return False
        
        print(f"✅ Deeplink generated successfully")
        print(f"🔗 {deeplink[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating deeplink: {e}")
        return False

def test_template_rendering():
    """Test template rendering with different options"""
    print("\n🧪 Testing template rendering...")
    
    try:
        from json_installer_generator import InstallerTemplate
        
        # Test modern template
        modern_template = InstallerTemplate.get_modern_template()
        if len(modern_template) < 5000:
            print("❌ Modern template seems too small")
            return False
        
        # Test minimal template  
        minimal_template = InstallerTemplate.get_minimal_template()
        if len(minimal_template) < 500:
            print("❌ Minimal template seems too small")
            return False
        
        print("✅ Templates loaded successfully")
        print(f"📊 Modern: {len(modern_template)} chars, Minimal: {len(minimal_template)} chars")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing templates: {e}")
        return False

def test_cli_interface():
    """Test command line interface"""
    print("\n🧪 Testing CLI interface...")
    
    try:
        # Test validation only
        result = subprocess.run([
            sys.executable, "json_installer_generator.py", 
            "example_config.json", "--validate-only"
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ Validation failed: {result.stderr}")
            return False
        
        print("✅ CLI validation successful")
        
        # Test generation without deployment
        with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as f:
            output_path = f.name
        
        try:
            result = subprocess.run([
                sys.executable, "json_installer_generator.py", 
                "example_config.json", "-o", output_path
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Generation failed: {result.stderr}")
                return False
            
            if not os.path.exists(output_path):
                print("❌ Output file not created")
                return False
            
            print("✅ CLI generation successful")
            return True
            
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)
                
    except Exception as e:
        print(f"❌ Error testing CLI: {e}")
        return False

def test_github_deployer_setup():
    """Test GitHub deployer initialization (without actual deployment)"""
    print("\n🧪 Testing GitHub deployer setup...")
    
    try:
        from github_deployer import GitHubDeployer, DeploymentManager
        
        # Test deployer initialization with dummy token
        os.environ["TEST_GITHUB_TOKEN"] = "dummy_token_for_testing"
        
        try:
            deployer = GitHubDeployer("test/repo", "dummy_token_for_testing")
            print("✅ GitHub deployer initialized")
        except Exception as e:
            print(f"❌ Failed to initialize deployer: {e}")
            return False
        
        # Test deployment manager initialization
        test_config = {
            "name": "Test Server",
            "deployment": {
                "github": {
                    "repository": "test/repo",
                    "token_env": "TEST_GITHUB_TOKEN"
                }
            }
        }
        
        try:
            manager = DeploymentManager(test_config)
            print("✅ Deployment manager initialized")
        except Exception as e:
            print(f"❌ Failed to initialize deployment manager: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing GitHub deployer: {e}")
        return False
    finally:
        if "TEST_GITHUB_TOKEN" in os.environ:
            del os.environ["TEST_GITHUB_TOKEN"]

def run_all_tests():
    """Run all tests and report results"""
    print("🚀 Starting JSON Installer Generator Test Suite\n")
    
    tests = [
        ("Schema Validation", test_schema_validation),
        ("Installer Generation", test_installer_generation), 
        ("Deeplink Generation", test_deeplink_generation),
        ("Template Rendering", test_template_rendering),
        ("CLI Interface", test_cli_interface),
        ("GitHub Deployer Setup", test_github_deployer_setup),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "="*60)
    print("🏆 TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status:<8} {test_name}")
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {passed + failed}, Passed: {passed}, Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 All tests passed! The JSON Installer Generator is ready to use.")
        return True
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)