# Cheat Engine Version Detection Clients

This directory contains multiple clients that demonstrate how to get Cheat Engine version information using the MCP server architecture. These clients provide the equivalent functionality to Cheat Engine's `getCEVersion()` with enhanced capabilities.

## Available Clients

### 1. `ce_version_simple.py` - Simple getCEVersion Equivalent
**Best for: Quick version checks**

The simplest way to get Cheat Engine version, equivalent to the original `getCEVersion()` function.

```python
from ce_version_simple import getCEVersion

version = getCEVersion()
print(f"Cheat Engine version: {version}")
```

**Features:**
- ✅ Direct equivalent to `getCEVersion()`
- ✅ Minimal dependencies
- ✅ Fast execution
- ✅ Simple API

### 2. `ce_version_client.py` - Direct Bridge Client
**Best for: Direct access to CE bridge functionality**

Uses the Cheat Engine bridge directly for version detection with comprehensive analysis.

```python
from ce_version_client import CheatEngineVersionClient

client = CheatEngineVersionClient()
version = client.get_basic_version()
comprehensive_info = client.get_comprehensive_version_info()
```

**Features:**
- ✅ Direct bridge access
- ✅ Basic and comprehensive detection
- ✅ JSON output support
- ✅ Detailed installation analysis

### 3. `mcp_ce_version_client.py` - MCP Tools Client
**Best for: Using MCP server tools interface**

Demonstrates how to use the MCP server's version detection tools.

```python
from mcp_ce_version_client import MCPCheatEngineVersionClient

client = MCPCheatEngineVersionClient()
basic_version = client.get_basic_version_via_mcp()
comprehensive = client.get_comprehensive_version_via_mcp()
```

**Features:**
- ✅ MCP tool interface
- ✅ Server-based detection
- ✅ Formatted output
- ✅ Tool comparison

### 4. `complete_ce_version_client.py` - Complete Solution
**Best for: Production use and comprehensive analysis**

The most complete client with all detection methods, performance comparison, and fallback options.

```python
from complete_ce_version_client import CompleteCEVersionClient

client = CompleteCEVersionClient()

# Simple usage (getCEVersion equivalent)
version = client.getCEVersion()

# With method information
result = client.get_version_with_method()
print(f"Version: {result['version']} detected via {result['method']}")

# Comprehensive analysis
all_info = client.get_all_version_info()
```

**Features:**
- ✅ Multiple detection methods
- ✅ Method comparison and consensus
- ✅ Performance benchmarking
- ✅ Fallback mechanisms
- ✅ Complete API coverage

## Quick Start

### Option 1: Simple Version Check
```bash
cd clients
python ce_version_simple.py
```

### Option 2: Complete Demonstration
```bash
cd clients
python complete_ce_version_client.py
```

## API Reference

### Basic Version Detection (getCEVersion equivalent)

All clients provide a way to get the basic version string:

```python
# Method 1: Direct function call
from ce_version_simple import getCEVersion
version = getCEVersion()

# Method 2: Client class
from complete_ce_version_client import CompleteCEVersionClient
client = CompleteCEVersionClient()
version = client.getCEVersion()
```

### Comprehensive Version Information

For detailed analysis including installation paths, detection methods, and system information:

```python
from complete_ce_version_client import CompleteCEVersionClient

client = CompleteCEVersionClient()
info = client.get_all_version_info()

print(f"Detected Version: {info['summary']['detected_version']}")
print(f"Methods Available: {len(info['methods'])}")
print(f"Consensus: {info['summary']['consensus']}")
```

## Detection Methods

The clients use multiple detection methods for maximum reliability:

1. **File System Detection** - Scans common installation paths
2. **Running Process Detection** - Checks for running CE processes
3. **Registry Detection** - Reads installation info from Windows registry
4. **Alternative Installation Search** - Searches additional locations

## Output Examples

### Basic Version (getCEVersion equivalent)
```
7.5.0.7461
```

### Comprehensive Analysis
```
🔍 Cheat Engine Version Information
========================================
📋 Version: 7.5.0.7461
📁 Installation Path: C:\dbengine
🎯 Executable: C:\dbengine\dbengine-x86_64.exe
✅ Detection Methods: file_system, running_process
```

### JSON Output (for programmatic use)
```json
{
  "detected": true,
  "version": "7.5.0.7461",
  "installation_path": "C:\\dbengine",
  "executable_path": "C:\\dbengine\\dbengine-x86_64.exe",
  "detection_methods": [
    {
      "method": "file_system",
      "status": "success",
      "path": "C:\\dbengine"
    }
  ]
}
```

## Error Handling

All clients handle errors gracefully:

- **CE Not Found**: Returns "Not Found" or "Cheat Engine not detected"
- **Access Errors**: Returns error message with details
- **Multiple Results**: Shows consensus or conflict information

## Performance

Benchmark results (100 calls):
- **Direct Bridge**: ~0.0001s per call
- **MCP Tools**: ~0.0001s per call

Both methods are extremely fast for production use.

## Integration Examples

### Web Service Integration
```python
from flask import Flask, jsonify
from complete_ce_version_client import CompleteCEVersionClient

app = Flask(__name__)
client = CompleteCEVersionClient()

@app.route('/ce-version')
def get_ce_version():
    return jsonify({
        'version': client.getCEVersion(),
        'timestamp': time.time()
    })
```

### CLI Tool Integration
```python
import argparse
from complete_ce_version_client import CompleteCEVersionClient

def main():
    parser = argparse.ArgumentParser(description='Get CE version')
    parser.add_argument('--format', choices=['simple', 'json'], default='simple')
    args = parser.parse_args()
    
    client = CompleteCEVersionClient()
    
    if args.format == 'simple':
        print(client.getCEVersion())
    else:
        print(json.dumps(client.get_all_version_info(), indent=2))

if __name__ == '__main__':
    main()
```

### Automated Testing Integration
```python
import unittest
from complete_ce_version_client import CompleteCEVersionClient

class TestCEVersion(unittest.TestCase):
    def setUp(self):
        self.client = CompleteCEVersionClient()
    
    def test_version_detection(self):
        version = self.client.getCEVersion()
        self.assertNotEqual(version, "Not Found")
        self.assertRegex(version, r'\d+\.\d+')
    
    def test_method_consensus(self):
        info = self.client.get_all_version_info()
        self.assertTrue(info['summary']['consensus'])
```

## Requirements

- Python 3.7+
- Windows OS (for Cheat Engine compatibility)
- Access to Cheat Engine installation (for detection)

## Notes

- All clients work with the existing MCP server architecture
- No additional dependencies required beyond the server components
- Compatible with all Cheat Engine versions that support version detection
- Thread-safe for concurrent use
- Minimal memory footprint

## Troubleshooting

### "Bridge not available" error
- Ensure the server path is correct
- Check that CheatEngineBridge can be imported
- Verify file permissions

### "MCP tools not available" error
- Ensure main.py can be imported from server directory
- Check that MCP tools are properly defined
- Verify server initialization

### "Not Found" result when CE is installed
- Check common installation paths
- Verify CE executable is present
- Try running as administrator for registry access
