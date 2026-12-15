#!/usr/bin/env python3
"""
Simple getCEVersion Client
Simple example showing how to get Cheat Engine version using the MCP server.
This is the simplest way to get CE version - equivalent to getCEVersion().
"""

import sys
import os

def getCEVersion():
    """Get Cheat Engine version - equivalent to original getCEVersion()
    
    Returns:
        str: Version string (e.g., "7.5.0.7461") or "Not Found"
    """
    try:
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        sys.path.insert(0, server_path)
        
        # Import and use the Cheat Engine bridge
        from cheatengine.ce_bridge import CheatEngineBridge
        
        # Create bridge and get version
        bridge = CheatEngineBridge()
        
        if bridge.ce_installation.available:
            return bridge.ce_installation.version
        else:
            return "Not Found"
            
    except Exception as e:
        return f"Error: {str(e)}"

def getCEVersionMCP():
    """Get Cheat Engine version using MCP tools
    
    Returns:
        str: Version string or error message
    """
    try:
        # Add server path for imports
        project_root = os.path.dirname(os.path.dirname(__file__))
        server_path = os.path.join(project_root, 'server')
        sys.path.insert(0, server_path)
        
        # Import and call the MCP tool directly
        from main import get_cheat_engine_basic_version
        
        return get_cheat_engine_basic_version()
        
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    """Simple demonstration of CE version detection"""
    print("🎯 Simple Cheat Engine Version Detection")
    print("=" * 50)
    
    # Method 1: Direct bridge (fastest)
    print("Method 1 - Direct Bridge:")
    version1 = getCEVersion()
    print(f"  Result: {version1}")
    
    # Method 2: MCP tool
    print("\nMethod 2 - MCP Tool:")
    version2 = getCEVersionMCP()
    print(f"  Result: {version2}")
    
    # Show comparison
    print(f"\nComparison:")
    if version1 == version2:
        print(f"  ✅ Both methods agree: {version1}")
    else:
        print(f"  ⚠️ Methods differ:")
        print(f"    Direct: {version1}")
        print(f"    MCP:    {version2}")
    
    print("\n💡 Usage in your code:")
    print("from ce_version_simple import getCEVersion")
    print("version = getCEVersion()")
    print("print(f'Cheat Engine version: {version}')")

if __name__ == "__main__":
    main()
