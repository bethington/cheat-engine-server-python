#!/usr/bin/env python3
"""
MCP Cheat Engine Version Detection Client
Direct client for getting CE version using both basic and comprehensive detection methods.
Provides access to getCEVersion functionality through MCP server architecture.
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
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CheatEngineVersionClient:
    """MCP Client for Cheat Engine Version Detection
    
    This client provides direct access to Cheat Engine version information
    through the MCP server architecture. It offers both basic version detection
    (equivalent to getCEVersion) and comprehensive analysis.
    """
    
    def __init__(self):
        """Initialize the version detection client"""
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        sys.path.insert(0, server_path)
        
        try:
            # Import Cheat Engine bridge directly
            from cheatengine.ce_bridge import CheatEngineBridge
            self.ce_bridge = CheatEngineBridge()
            logger.info("✅ Cheat Engine bridge initialized successfully")
            
            # Check if CE is available
            if self.ce_bridge.ce_installation.available:
                logger.info(f"✅ Cheat Engine detected: {self.ce_bridge.ce_installation.version}")
            else:
                logger.warning("⚠️ Cheat Engine not immediately detected")
            
        except ImportError as e:
            logger.error(f"❌ Failed to import Cheat Engine bridge: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Error initializing Cheat Engine bridge: {e}")
            raise
    
    def get_basic_version(self) -> str:
        """Get basic Cheat Engine version (equivalent to getCEVersion)
        
        Returns:
            Version string (e.g., "7.5.0.7461") or error message
        """
        try:
            logger.info("🔍 Getting basic CE version...")
            
            # Use the already detected version from installation
            if self.ce_bridge.ce_installation.available:
                version = self.ce_bridge.ce_installation.version
                if version and version != "Unknown":
                    logger.info(f"✅ Basic version detected: {version}")
                    return version
            
            # If no version from installation, try to get from executable
            if self.ce_bridge.ce_installation.executable:
                version = self.ce_bridge._get_ce_version(Path(self.ce_bridge.ce_installation.executable))
                if version and version != "Unknown":
                    logger.info(f"✅ Version from executable: {version}")
                    return version
            
            logger.warning("⚠️ Cheat Engine version not detected")
            return "Cheat Engine version not detected"
                
        except Exception as e:
            logger.error(f"❌ Error getting basic CE version: {e}")
            return f"Error: {str(e)}"
    
    def get_comprehensive_version_info(self) -> Dict[str, Any]:
        """Get comprehensive Cheat Engine version and installation information
        
        Returns:
            Dictionary containing detailed version information
        """
        try:
            logger.info("🔍 Getting comprehensive CE version information...")
            
            version_info = self.ce_bridge.get_cheat_engine_version_info()
            
            if not version_info:
                logger.warning("⚠️ No version information available")
                return {"error": "Cheat Engine not found on this system"}
            
            logger.info("✅ Comprehensive version information retrieved")
            return version_info
            
        except Exception as e:
            logger.error(f"❌ Error getting comprehensive CE version: {e}")
            return {"error": str(e)}
    
    def format_comprehensive_info(self, version_info: Dict[str, Any]) -> str:
        """Format comprehensive version information for display
        
        Args:
            version_info: Dictionary from get_comprehensive_version_info()
            
        Returns:
            Formatted string for display
        """
        if "error" in version_info:
            return f"❌ {version_info['error']}"
        
        result = []
        result.append("🔍 Cheat Engine Version Information")
        result.append("=" * 50)
        
        # Basic installation info
        if version_info.get('detected'):
            result.append("✅ Status: Cheat Engine Detected")
        else:
            result.append("❌ Status: Cheat Engine Not Detected")
        
        if version_info.get('version'):
            result.append(f"📋 Version: {version_info['version']}")
        
        if version_info.get('installation_path'):
            result.append(f"📁 Installation Path: {version_info['installation_path']}")
        
        if version_info.get('executable_path'):
            result.append(f"🎯 Executable: {version_info['executable_path']}")
        
        # Detection methods
        detection_methods = version_info.get('detection_methods', [])
        if detection_methods:
            result.append("\n🔬 Detection Methods:")
            for method in detection_methods:
                status_icon = "✅" if method.get('status') == 'success' else "❌"
                method_name = method.get('method', 'unknown').replace('_', ' ').title()
                result.append(f"  {status_icon} {method_name}")
                
                if method.get('status') == 'success' and method.get('path'):
                    result.append(f"      Path: {method['path']}")
                elif method.get('status') == 'error' and method.get('error'):
                    result.append(f"      Error: {method['error']}")
        
        # Running processes
        running_processes = version_info.get('running_processes', [])
        if running_processes:
            result.append(f"\n🔄 Running Processes ({len(running_processes)}):")
            for proc in running_processes[:3]:  # Show first 3
                result.append(f"  • PID {proc.get('pid', 'N/A')}: {proc.get('name', 'Unknown')}")
                if proc.get('version'):
                    result.append(f"    Version: {proc['version']}")
        
        # Registry information
        registry_info = version_info.get('registry_info', {})
        if registry_info:
            result.append(f"\n📝 Registry Information ({len(registry_info)} entries):")
            for reg_key, reg_data in list(registry_info.items())[:2]:  # Show first 2
                key_name = reg_key.split('\\')[-1]
                result.append(f"  • {key_name}")
                if reg_data.get('display_version'):
                    result.append(f"    Version: {reg_data['display_version']}")
                if reg_data.get('install_location'):
                    result.append(f"    Location: {reg_data['install_location']}")
        
        # Alternative installations
        alternatives = version_info.get('alternative_installations', [])
        if alternatives:
            result.append(f"\n🔄 Alternative Installations ({len(alternatives)}):")
            for alt in alternatives[:3]:  # Show first 3
                result.append(f"  • {alt.get('path', 'Unknown')}")
                if alt.get('version'):
                    result.append(f"    Version: {alt['version']}")
        
        return "\n".join(result)
    
    def demo_basic_version(self):
        """Demonstrate basic version detection (getCEVersion equivalent)"""
        print("\n" + "="*60)
        print("🎯 BASIC VERSION DETECTION (getCEVersion equivalent)")
        print("="*60)
        
        version = self.get_basic_version()
        print(f"Cheat Engine Version: {version}")
        
        return version
    
    def demo_comprehensive_analysis(self):
        """Demonstrate comprehensive version analysis"""
        print("\n" + "="*60)
        print("🔬 COMPREHENSIVE VERSION ANALYSIS")
        print("="*60)
        
        version_info = self.get_comprehensive_version_info()
        formatted_info = self.format_comprehensive_info(version_info)
        print(formatted_info)
        
        return version_info
    
    def demo_json_output(self):
        """Demonstrate JSON output for programmatic use"""
        print("\n" + "="*60)
        print("📄 JSON OUTPUT (for programmatic use)")
        print("="*60)
        
        version_info = self.get_comprehensive_version_info()
        json_output = json.dumps(version_info, indent=2, default=str)
        print(json_output)
        
        return version_info
    
    def run_all_demos(self):
        """Run all demonstration methods"""
        print("🚀 Cheat Engine Version Detection Client")
        print("📅 Demonstrates both basic and comprehensive CE version detection")
        print("🎯 Provides direct access to getCEVersion functionality via MCP")
        
        try:
            # Basic version demo
            basic_version = self.demo_basic_version()
            
            # Comprehensive analysis demo
            comprehensive_info = self.demo_comprehensive_analysis()
            
            # JSON output demo
            json_info = self.demo_json_output()
            
            # Summary
            print("\n" + "="*60)
            print("📊 SUMMARY")
            print("="*60)
            print(f"✅ Basic Version: {basic_version}")
            
            if comprehensive_info.get('detected'):
                print("✅ Comprehensive Analysis: Success")
                methods_count = len(comprehensive_info.get('detection_methods', []))
                print(f"🔬 Detection Methods: {methods_count}")
                
                processes_count = len(comprehensive_info.get('running_processes', []))
                if processes_count > 0:
                    print(f"🔄 Running Processes: {processes_count}")
                
                registry_count = len(comprehensive_info.get('registry_info', {}))
                if registry_count > 0:
                    print(f"📝 Registry Entries: {registry_count}")
                
                alternatives_count = len(comprehensive_info.get('alternative_installations', []))
                if alternatives_count > 0:
                    print(f"🔄 Alternative Installations: {alternatives_count}")
            else:
                print("❌ Comprehensive Analysis: No CE detected")
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {e}")
            print(f"\n❌ Error during demonstration: {e}")

def main():
    """Main function for standalone execution"""
    try:
        # Create and run the client
        client = CheatEngineVersionClient()
        client.run_all_demos()
        
    except KeyboardInterrupt:
        print("\n⏹️ Client stopped by user")
    except Exception as e:
        logger.error(f"❌ Client failed: {e}")
        print(f"\n❌ Client failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
