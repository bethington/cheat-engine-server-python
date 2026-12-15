#!/usr/bin/env python3
"""
Complete Cheat Engine Version Detection Client
Comprehensive client demonstrating all methods to get CE version through MCP server:
1. Direct bridge access
2. MCP tool calls
3. Async MCP protocol (if available)

This provides the complete getCEVersion functionality equivalent.
"""

import asyncio
import json
import logging
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CompleteCEVersionClient:
    """Complete Cheat Engine Version Detection Client
    
    Provides multiple ways to access CE version information:
    - Direct bridge access (fastest)
    - MCP tool calls (server interface)
    - Comprehensive analysis (detailed)
    
    Equivalent to Cheat Engine's getCEVersion() with enhanced capabilities.
    """
    
    def __init__(self):
        """Initialize the complete version detection client"""
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        sys.path.insert(0, server_path)
        
        # Initialize components
        self.bridge = None
        self.mcp_tools_available = False
        
        self._init_bridge()
        self._init_mcp_tools()
        
        logger.info("✅ Complete CE Version Client initialized")
    
    def _init_bridge(self):
        """Initialize direct Cheat Engine bridge"""
        try:
            from cheatengine.ce_bridge import CheatEngineBridge
            self.bridge = CheatEngineBridge()
            
            if self.bridge.ce_installation.available:
                logger.info(f"✅ Direct bridge: CE {self.bridge.ce_installation.version} detected")
            else:
                logger.warning("⚠️ Direct bridge: CE not immediately detected")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize bridge: {e}")
            self.bridge = None
    
    def _init_mcp_tools(self):
        """Initialize MCP tools access"""
        try:
            from main import get_cheat_engine_basic_version, get_cheat_engine_version
            self.get_basic_version_tool = get_cheat_engine_basic_version
            self.get_comprehensive_tool = get_cheat_engine_version
            self.mcp_tools_available = True
            logger.info("✅ MCP tools access initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize MCP tools: {e}")
            self.mcp_tools_available = False
    
    # ==========================================
    # DIRECT BRIDGE ACCESS METHODS
    # ==========================================
    
    def get_version_direct(self) -> str:
        """Get CE version using direct bridge access (fastest method)
        
        Returns:
            Version string or error message
        """
        if not self.bridge:
            return "Bridge not available"
        
        try:
            if self.bridge.ce_installation.available:
                return self.bridge.ce_installation.version
            else:
                return "Cheat Engine not detected"
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_installation_info_direct(self) -> Dict[str, Any]:
        """Get installation info using direct bridge access
        
        Returns:
            Installation information dictionary
        """
        if not self.bridge:
            return {"error": "Bridge not available"}
        
        try:
            return self.bridge.get_ce_installation_info()
        except Exception as e:
            return {"error": str(e)}
    
    def get_comprehensive_info_direct(self) -> Dict[str, Any]:
        """Get comprehensive version info using direct bridge access
        
        Returns:
            Comprehensive version information dictionary
        """
        if not self.bridge:
            return {"error": "Bridge not available"}
        
        try:
            return self.bridge.get_cheat_engine_version_info()
        except Exception as e:
            return {"error": str(e)}
    
    # ==========================================
    # MCP TOOL ACCESS METHODS
    # ==========================================
    
    def get_version_mcp_basic(self) -> str:
        """Get CE version using MCP basic tool
        
        Returns:
            Version string from MCP tool
        """
        if not self.mcp_tools_available:
            return "MCP tools not available"
        
        try:
            return self.get_basic_version_tool()
        except Exception as e:
            return f"MCP Error: {str(e)}"
    
    def get_version_mcp_comprehensive(self) -> str:
        """Get CE version using MCP comprehensive tool
        
        Returns:
            Formatted comprehensive information from MCP tool
        """
        if not self.mcp_tools_available:
            return "MCP tools not available"
        
        try:
            return self.get_comprehensive_tool()
        except Exception as e:
            return f"MCP Error: {str(e)}"
    
    # ==========================================
    # UNIFIED ACCESS METHODS
    # ==========================================
    
    def getCEVersion(self) -> str:
        """Get Cheat Engine version (equivalent to original getCEVersion)
        
        This method provides the exact equivalent of Cheat Engine's getCEVersion()
        function, trying multiple detection methods for maximum reliability.
        
        Returns:
            Version string (e.g., "7.5.0.7461") or "Not Found"
        """
        # Try direct bridge first (fastest)
        if self.bridge:
            version = self.get_version_direct()
            if version and version not in ["Cheat Engine not detected", "Bridge not available"]:
                return version
        
        # Try MCP tool as fallback
        if self.mcp_tools_available:
            version = self.get_version_mcp_basic()
            if version and "Error" not in version and "not detected" not in version.lower():
                return version
        
        return "Not Found"
    
    def get_version_with_method(self) -> Dict[str, str]:
        """Get version with information about which method succeeded
        
        Returns:
            Dictionary with version and method used
        """
        result = {"version": "Not Found", "method": "None", "available_methods": []}
        
        # Check what methods are available
        if self.bridge:
            result["available_methods"].append("direct_bridge")
        if self.mcp_tools_available:
            result["available_methods"].append("mcp_tools")
        
        # Try direct bridge
        if self.bridge:
            version = self.get_version_direct()
            if version and version not in ["Cheat Engine not detected", "Bridge not available"]:
                result["version"] = version
                result["method"] = "direct_bridge"
                return result
        
        # Try MCP tools
        if self.mcp_tools_available:
            version = self.get_version_mcp_basic()
            if version and "Error" not in version and "not detected" not in version.lower():
                result["version"] = version
                result["method"] = "mcp_tools"
                return result
        
        return result
    
    def get_all_version_info(self) -> Dict[str, Any]:
        """Get version information from all available methods
        
        Returns:
            Comprehensive comparison of all methods
        """
        info = {
            "timestamp": time.time(),
            "methods": {},
            "summary": {}
        }
        
        # Direct bridge method
        if self.bridge:
            try:
                direct_version = self.get_version_direct()
                direct_comprehensive = self.get_comprehensive_info_direct()
                
                info["methods"]["direct_bridge"] = {
                    "available": True,
                    "basic_version": direct_version,
                    "comprehensive": direct_comprehensive,
                    "installation_available": self.bridge.ce_installation.available,
                    "installation_path": self.bridge.ce_installation.path,
                    "executable_path": self.bridge.ce_installation.executable
                }
            except Exception as e:
                info["methods"]["direct_bridge"] = {
                    "available": False,
                    "error": str(e)
                }
        else:
            info["methods"]["direct_bridge"] = {"available": False, "error": "Bridge not initialized"}
        
        # MCP tools method
        if self.mcp_tools_available:
            try:
                mcp_basic = self.get_version_mcp_basic()
                mcp_comprehensive = self.get_version_mcp_comprehensive()
                
                info["methods"]["mcp_tools"] = {
                    "available": True,
                    "basic_version": mcp_basic,
                    "comprehensive_formatted": mcp_comprehensive
                }
            except Exception as e:
                info["methods"]["mcp_tools"] = {
                    "available": False,
                    "error": str(e)
                }
        else:
            info["methods"]["mcp_tools"] = {"available": False, "error": "MCP tools not initialized"}
        
        # Create summary
        versions = []
        for method_name, method_info in info["methods"].items():
            if method_info.get("available") and method_info.get("basic_version"):
                version = method_info["basic_version"]
                if version not in ["Not Found", "Cheat Engine not detected", "Bridge not available"]:
                    versions.append((method_name, version))
        
        if versions:
            # Check if all methods agree
            unique_versions = list(set([v[1] for v in versions]))
            info["summary"]["consensus"] = len(unique_versions) == 1
            info["summary"]["detected_version"] = unique_versions[0] if len(unique_versions) == 1 else "Conflict"
            info["summary"]["methods_agreeing"] = len(versions)
        else:
            info["summary"]["consensus"] = False
            info["summary"]["detected_version"] = "Not Found"
            info["summary"]["methods_agreeing"] = 0
        
        return info
    
    # ==========================================
    # DEMONSTRATION METHODS
    # ==========================================
    
    def demo_basic_usage(self):
        """Demonstrate basic getCEVersion equivalent usage"""
        print("\n" + "="*70)
        print("🎯 BASIC USAGE (getCEVersion equivalent)")
        print("="*70)
        
        version = self.getCEVersion()
        print(f"Cheat Engine Version: {version}")
        
        # Show which method was used
        version_with_method = self.get_version_with_method()
        print(f"Detection Method: {version_with_method['method']}")
        print(f"Available Methods: {', '.join(version_with_method['available_methods'])}")
        
        return version
    
    def demo_method_comparison(self):
        """Demonstrate comparison of all detection methods"""
        print("\n" + "="*70)
        print("⚖️ METHOD COMPARISON")
        print("="*70)
        
        all_info = self.get_all_version_info()
        
        print("📊 Results by Method:")
        for method_name, method_info in all_info["methods"].items():
            if method_info.get("available"):
                version = method_info.get("basic_version", "Unknown")
                print(f"  ✅ {method_name}: {version}")
            else:
                error = method_info.get("error", "Unknown error")
                print(f"  ❌ {method_name}: {error}")
        
        print(f"\n🎯 Summary:")
        summary = all_info["summary"]
        print(f"  Consensus: {'✅ Yes' if summary['consensus'] else '❌ No'}")
        print(f"  Detected Version: {summary['detected_version']}")
        print(f"  Methods Agreeing: {summary['methods_agreeing']}")
        
        return all_info
    
    def demo_comprehensive_analysis(self):
        """Demonstrate comprehensive version analysis"""
        print("\n" + "="*70)
        print("🔬 COMPREHENSIVE ANALYSIS")
        print("="*70)
        
        if self.mcp_tools_available:
            comprehensive = self.get_version_mcp_comprehensive()
            print(comprehensive)
        else:
            print("❌ MCP comprehensive analysis not available")
            
            # Fallback to direct bridge comprehensive info
            if self.bridge:
                print("📋 Using direct bridge comprehensive info:")
                comp_info = self.get_comprehensive_info_direct()
                print(json.dumps(comp_info, indent=2, default=str))
    
    def demo_performance_comparison(self):
        """Demonstrate performance comparison of different methods"""
        print("\n" + "="*70)
        print("⚡ PERFORMANCE COMPARISON")
        print("="*70)
        
        iterations = 100
        
        # Test direct bridge
        if self.bridge:
            start_time = time.time()
            for _ in range(iterations):
                self.get_version_direct()
            direct_time = time.time() - start_time
            print(f"✅ Direct Bridge: {direct_time:.4f}s ({iterations} calls)")
        else:
            print("❌ Direct Bridge: Not available")
        
        # Test MCP tools
        if self.mcp_tools_available:
            start_time = time.time()
            for _ in range(iterations):
                self.get_version_mcp_basic()
            mcp_time = time.time() - start_time
            print(f"✅ MCP Tools: {mcp_time:.4f}s ({iterations} calls)")
        else:
            print("❌ MCP Tools: Not available")
    
    def run_complete_demo(self):
        """Run complete demonstration of all capabilities"""
        print("🚀 Complete Cheat Engine Version Detection Client")
        print("📅 Comprehensive demonstration of CE version detection methods")
        print("🎯 Provides getCEVersion equivalent with enhanced capabilities")
        
        try:
            # Basic usage demo
            basic_version = self.demo_basic_usage()
            
            # Method comparison
            comparison_info = self.demo_method_comparison()
            
            # Comprehensive analysis
            self.demo_comprehensive_analysis()
            
            # Performance comparison
            self.demo_performance_comparison()
            
            # Usage examples
            print("\n" + "="*70)
            print("💡 USAGE EXAMPLES")
            print("="*70)
            print("# Simple version check (equivalent to CE getCEVersion)")
            print("client = CompleteCEVersionClient()")
            print("version = client.getCEVersion()")
            print("print(f'CE Version: {version}')")
            print()
            print("# Get version with detection method info")
            print("result = client.get_version_with_method()")
            print("print(f'Version: {result[\"version\"]} via {result[\"method\"]}')")
            print()
            print("# Comprehensive analysis")
            print("all_info = client.get_all_version_info()")
            print("print(json.dumps(all_info, indent=2))")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Complete demo failed: {e}")
            print(f"\n❌ Error during demonstration: {e}")
            return False

def main():
    """Main function for standalone execution"""
    try:
        # Create and run the complete client
        client = CompleteCEVersionClient()
        success = client.run_complete_demo()
        
        if success:
            print("\n✅ All demonstrations completed successfully")
        else:
            print("\n❌ Some demonstrations failed")
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n⏹️ Client stopped by user")
    except Exception as e:
        logger.error(f"❌ Client failed: {e}")
        print(f"\n❌ Client failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
