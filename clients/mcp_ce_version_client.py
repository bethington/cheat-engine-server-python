#!/usr/bin/env python3
"""
MCP Protocol Cheat Engine Version Client
Demonstrates using the MCP server tools through the protocol interface.
This shows how to call the get_cheat_engine_version and get_cheat_engine_basic_version tools.
"""

import asyncio
import json
import logging
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import subprocess
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MCPCheatEngineVersionClient:
    """MCP Protocol client for Cheat Engine Version Detection
    
    This client demonstrates how to interact with the MCP server's version
    detection tools through the actual MCP protocol interface.
    """
    
    def __init__(self):
        """Initialize the MCP protocol client"""
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        self.server_path = server_path
        sys.path.insert(0, server_path)
        
        logger.info("✅ MCP Protocol client initialized")
    
    def call_mcp_tool_direct(self, tool_name: str) -> str:
        """Call an MCP tool directly by importing and executing it
        
        Args:
            tool_name: Name of the MCP tool to call
            
        Returns:
            Tool result as string
        """
        try:
            logger.info(f"🔧 Calling MCP tool: {tool_name}")
            
            # Import the main server module to get access to the tools
            from main import get_cheat_engine_basic_version, get_cheat_engine_version
            
            if tool_name == "get_cheat_engine_basic_version":
                result = get_cheat_engine_basic_version()
            elif tool_name == "get_cheat_engine_version":
                result = get_cheat_engine_version()
            else:
                return f"❌ Unknown tool: {tool_name}"
            
            logger.info(f"✅ Tool {tool_name} executed successfully")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error calling MCP tool {tool_name}: {e}")
            return f"Error: {str(e)}"
    
    def get_basic_version_via_mcp(self) -> str:
        """Get basic CE version using MCP tool
        
        Returns:
            Version string from MCP tool
        """
        return self.call_mcp_tool_direct("get_cheat_engine_basic_version")
    
    def get_comprehensive_version_via_mcp(self) -> str:
        """Get comprehensive CE version using MCP tool
        
        Returns:
            Formatted version info from MCP tool
        """
        return self.call_mcp_tool_direct("get_cheat_engine_version")
    
    def demo_mcp_basic_version(self):
        """Demonstrate basic version detection via MCP tool"""
        print("\n" + "="*70)
        print("🎯 MCP TOOL: get_cheat_engine_basic_version")
        print("="*70)
        print("📋 This is equivalent to calling getCEVersion() in Cheat Engine")
        
        result = self.get_basic_version_via_mcp()
        print(f"\nResult: {result}")
        
        return result
    
    def demo_mcp_comprehensive_version(self):
        """Demonstrate comprehensive version detection via MCP tool"""
        print("\n" + "="*70)
        print("🔬 MCP TOOL: get_cheat_engine_version")
        print("="*70)
        print("📋 This provides detailed version and installation analysis")
        
        result = self.get_comprehensive_version_via_mcp()
        print(f"\n{result}")
        
        return result
    
    def compare_direct_vs_mcp(self):
        """Compare direct bridge access vs MCP tool access"""
        print("\n" + "="*70)
        print("⚖️ COMPARISON: Direct Bridge vs MCP Tools")
        print("="*70)
        
        try:
            # Test direct bridge access
            print("🔧 Testing Direct Bridge Access:")
            from cheatengine.ce_bridge import CheatEngineBridge
            bridge = CheatEngineBridge()
            
            if bridge.ce_installation.available:
                direct_version = bridge.ce_installation.version
                print(f"✅ Direct: {direct_version}")
            else:
                direct_version = "Not detected"
                print(f"❌ Direct: {direct_version}")
            
            # Test MCP tool access
            print("\n🎯 Testing MCP Tool Access:")
            mcp_version = self.get_basic_version_via_mcp()
            print(f"✅ MCP Tool: {mcp_version}")
            
            # Compare results
            print(f"\n📊 Comparison:")
            print(f"  Direct Bridge: {direct_version}")
            print(f"  MCP Tool:      {mcp_version}")
            
            if direct_version == mcp_version:
                print("✅ Results match - MCP tool working correctly!")
            else:
                print("⚠️ Results differ - investigate discrepancy")
            
        except Exception as e:
            logger.error(f"❌ Comparison failed: {e}")
            print(f"❌ Error during comparison: {e}")
    
    def demo_all_mcp_tools(self):
        """Demonstrate all available MCP version tools"""
        print("🚀 MCP Cheat Engine Version Detection Tools")
        print("📅 Demonstrates MCP server tools for CE version detection")
        print("🎯 Shows both basic (getCEVersion) and comprehensive detection")
        
        try:
            # Demo basic version tool
            basic_result = self.demo_mcp_basic_version()
            
            # Demo comprehensive version tool
            comprehensive_result = self.demo_mcp_comprehensive_version()
            
            # Compare approaches
            self.compare_direct_vs_mcp()
            
            # Show available tools
            print("\n" + "="*70)
            print("🛠️ AVAILABLE MCP TOOLS")
            print("="*70)
            print("1. get_cheat_engine_basic_version()")
            print("   • Returns simple version string (e.g., '7.5.0.7461')")
            print("   • Equivalent to Cheat Engine's getCEVersion()")
            print("   • Fastest method for basic version detection")
            print()
            print("2. get_cheat_engine_version()")
            print("   • Returns comprehensive formatted analysis")
            print("   • Includes installation paths, detection methods")
            print("   • Shows running processes and registry info")
            print("   • Best for detailed system analysis")
            
            # Usage examples
            print("\n" + "="*70)
            print("💡 USAGE EXAMPLES")
            print("="*70)
            print("# Basic version check (equivalent to CE getCEVersion)")
            print("version = client.get_basic_version_via_mcp()")
            print("print(f'CE Version: {version}')")
            print()
            print("# Comprehensive analysis")
            print("analysis = client.get_comprehensive_version_via_mcp()")
            print("print(analysis)")
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {e}")
            print(f"\n❌ Error during demonstration: {e}")

def main():
    """Main function for standalone execution"""
    try:
        # Create and run the MCP client
        client = MCPCheatEngineVersionClient()
        client.demo_all_mcp_tools()
        
    except KeyboardInterrupt:
        print("\n⏹️ Client stopped by user")
    except Exception as e:
        logger.error(f"❌ Client failed: {e}")
        print(f"\n❌ Client failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
