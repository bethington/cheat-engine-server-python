#!/usr/bin/env python3
"""
Claude Desktop Cheat Engine Version Detection Client

This specialized client is designed to detect Cheat Engine versions 
specifically in Claude Desktop environments. It implements multiple detection
strategies and fallbacks to ensure reliable version detection.
"""

import asyncio
import json
import logging
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import time

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ClaudeDesktopCEVersionClient:
    """Specialized Client for CE Version Detection in Claude Desktop
    
    This client focuses specifically on detecting Cheat Engine versions
    when running within or alongside Claude Desktop environments.
    """
    
    def __init__(self):
        """Initialize the Claude Desktop version detection client"""
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        sys.path.insert(0, server_path)
        
        try:
            # Import required modules
            from cheatengine.ce_bridge import CheatEngineBridge
            from cheatengine.claude_desktop import get_ce_version, is_claude_desktop_running
            from cheatengine.version_detection import get_version_from_claude_desktop, get_comprehensive_version_info
            
            self.ce_bridge = CheatEngineBridge()
            self.get_ce_version_claude = get_ce_version
            self.is_claude_desktop_running = is_claude_desktop_running
            self.get_version_from_claude_desktop = get_version_from_claude_desktop
            self.get_comprehensive_version_info = get_comprehensive_version_info
            
            logger.info("✅ Claude Desktop CE version client initialized successfully")
            
        except ImportError as e:
            logger.error(f"❌ Failed to import required modules: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Error initializing Claude Desktop CE version client: {e}")
            raise
    
    def check_claude_environment(self) -> Dict[str, Any]:
        """Check if we're running in a Claude Desktop environment
        
        Returns:
            Dict with Claude Desktop environment information
        """
        info = {
            "is_claude_desktop": False,
            "detected_method": None,
            "details": {}
        }
        
        try:
            # Check if Claude Desktop is running
            is_running = self.is_claude_desktop_running()
            info["is_claude_desktop"] = is_running
            
            if is_running:
                info["detected_method"] = "window_detection"
                logger.info("✅ Claude Desktop environment detected")
                
                # Try to get more details
                try:
                    import psutil
                    import win32gui
                    import win32process
                    
                    def enum_windows_callback(hwnd, windows):
                        if "Claude" in win32gui.GetWindowText(hwnd):
                            try:
                                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                                proc = psutil.Process(pid)
                                windows.append({
                                    "title": win32gui.GetWindowText(hwnd),
                                    "pid": pid,
                                    "process_name": proc.name(),
                                    "create_time": proc.create_time()
                                })
                            except:
                                pass
                        return True
                        
                    claude_windows = []
                    win32gui.EnumWindows(enum_windows_callback, claude_windows)
                    
                    if claude_windows:
                        info["details"]["windows"] = claude_windows
                
                except Exception as e:
                    logger.debug(f"Could not get Claude Desktop details: {e}")
            else:
                logger.info("❌ Claude Desktop environment not detected")
            
        except Exception as e:
            logger.error(f"❌ Error checking Claude Desktop environment: {e}")
            info["error"] = str(e)
        
        return info
    
    def detect_ce_version(self) -> Dict[str, Any]:
        """Detect CE version using all available methods
        
        Returns:
            Dict with version information and detection details
        """
        results = {
            "detected": False,
            "version": None,
            "detection_method": None,
            "all_methods": {},
            "is_claude_desktop": False
        }
        
        try:
            # First check if we're in Claude Desktop environment
            claude_env = self.check_claude_environment()
            results["is_claude_desktop"] = claude_env["is_claude_desktop"]
            results["claude_environment"] = claude_env
            
            # Try direct Claude Desktop detection first
            logger.info("🔍 Trying direct Claude Desktop detection...")
            version = self.get_ce_version_claude()
            
            if version:
                results["detected"] = True
                results["version"] = version
                results["detection_method"] = "claude_desktop_direct"
                results["all_methods"]["claude_desktop_direct"] = version
                logger.info(f"✅ Version detected via direct Claude Desktop detection: {version}")
            else:
                logger.info("❌ Direct Claude Desktop detection failed")
            
            # Try version detection module
            if not results["detected"]:
                logger.info("🔍 Trying version detection module...")
                version = self.get_version_from_claude_desktop()
                
                if version:
                    results["detected"] = True
                    results["version"] = version
                    results["detection_method"] = "version_detection_module"
                    results["all_methods"]["version_detection_module"] = version
                    logger.info(f"✅ Version detected via version detection module: {version}")
                else:
                    logger.info("❌ Version detection module failed")
            
            # Try comprehensive version detection
            logger.info("🔍 Trying comprehensive version detection...")
            info = self.get_comprehensive_version_info()
            
            if info["version"]:
                # Add to results even if already detected
                results["all_methods"]["comprehensive"] = info["version"]
                
                if not results["detected"]:
                    results["detected"] = True
                    results["version"] = info["version"]
                    results["detection_method"] = f"comprehensive_{info['detection_method']}"
                    logger.info(f"✅ Version detected via comprehensive detection: {info['version']}")
                
                # Add all detected methods
                for method, value in info["all_methods"].items():
                    results["all_methods"][f"comprehensive_{method}"] = value
            else:
                logger.info("❌ Comprehensive detection failed")
            
            # If still not detected, try CE bridge
            if not results["detected"]:
                logger.info("🔍 Trying CE bridge...")
                
                if self.ce_bridge.ce_installation.available:
                    version = self.ce_bridge.ce_installation.version
                    
                    if version and version != "Unknown":
                        results["detected"] = True
                        results["version"] = version
                        results["detection_method"] = "ce_bridge_installation"
                        results["all_methods"]["ce_bridge_installation"] = version
                        logger.info(f"✅ Version detected via CE bridge installation: {version}")
                    else:
                        logger.info("❌ CE bridge installation has no version")
                else:
                    logger.info("❌ CE not available according to CE bridge")
                    
        except Exception as e:
            logger.error(f"❌ Error detecting CE version: {e}")
            results["error"] = str(e)
        
        return results
    
    def run_demonstration(self):
        """Run a demonstration of CE version detection in Claude Desktop
        
        This method shows all steps in the version detection process
        and displays comprehensive results.
        """
        print("\n🔍 Claude Desktop CE Version Detection Demonstration")
        print("====================================================\n")
        
        try:
            # Check Claude environment first
            print("Step 1: Checking Claude Desktop Environment...")
            claude_env = self.check_claude_environment()
            
            if claude_env["is_claude_desktop"]:
                print(f"✅ Claude Desktop detected (method: {claude_env['detected_method']})")
                if "windows" in claude_env.get("details", {}):
                    windows = claude_env["details"]["windows"]
                    print(f"   Found {len(windows)} Claude window(s):")
                    for i, window in enumerate(windows, 1):
                        print(f"   {i}. {window['title']} (PID: {window['pid']}, Process: {window['process_name']})")
            else:
                print("❌ Not running in Claude Desktop environment")
            
            print("\nStep 2: Running CE Version Detection...")
            results = self.detect_ce_version()
            
            if results["detected"]:
                print(f"✅ Cheat Engine detected: v{results['version']}")
                print(f"   Detection method: {results['detection_method']}")
                
                print("\nAll detection methods:")
                for method, version in results["all_methods"].items():
                    print(f"   ✓ {method}: {version}")
            else:
                print("❌ Cheat Engine version not detected")
                
                if "error" in results:
                    print(f"   Error: {results['error']}")
            
            print("\nDetailed Results:")
            print(json.dumps(results, indent=2))
            
        except Exception as e:
            logger.error(f"❌ Demonstration failed: {e}")
            print(f"\n❌ Error during demonstration: {e}")

def main():
    """Main function for standalone execution"""
    try:
        # Create and run the client
        client = ClaudeDesktopCEVersionClient()
        client.run_demonstration()
        
    except KeyboardInterrupt:
        print("\n⏹️ Client stopped by user")
    except Exception as e:
        logger.error(f"❌ Client failed: {e}")
        print(f"\n❌ Client failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
