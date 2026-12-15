# Claude Desktop Cheat Engine Version Detection

This documentation explains how to detect Cheat Engine versions in Claude Desktop environments and addresses common issues and solutions.

## Overview

When running in a Claude Desktop environment, the standard version detection methods for Cheat Engine may fail due to the sandboxed nature of the environment. This specialized implementation provides multiple detection strategies and fallback mechanisms to ensure reliable version detection in Claude Desktop.

## Quick Start

The simplest way to test Claude Desktop CE version detection is to run the specialized client:

```bash
python clients/claude_desktop_ce_version_client.py
```

This client will:

1. Check if Claude Desktop is running
2. Attempt to detect Cheat Engine using multiple methods
3. Provide comprehensive results and debug information

## Implementation Details

### Detection Strategies

The Claude Desktop version detection implements multiple approaches in order of reliability:

1. **Window Detection**: Searches for Claude Desktop windows and scans for Cheat Engine processes
2. **Module Inspection**: Examines loaded modules in the Claude process to find CE components
3. **Child Process Detection**: Looks for CE processes that might be launched by Claude
4. **Memory Scanning**: Scans for CE-specific patterns in memory
5. **Registry Inspection**: Checks registry entries related to CE

### Fallback Mechanisms

If the primary detection methods fail, the system will fall back to:

1. Generic process detection with Claude context awareness
2. Filename pattern analysis
3. Registry lookup for installed CE versions

## Troubleshooting

If version detection fails in Claude Desktop:

1. **Ensure CE is running**: Make sure Cheat Engine is actually running alongside Claude Desktop
2. **Check permissions**: The detection may require elevated permissions to access process memory
3. **Try alternative methods**: The comprehensive detection client provides multiple methods

## Integration with MCP Server

The Claude Desktop detection is fully integrated with the MCP server architecture:

```python
# Server-side usage
from server.cheatengine.claude_desktop import get_ce_version

# Direct detection
version = get_ce_version()
```

## Code Structure

- `claude_desktop.py`: Core implementation of Claude Desktop version detection
- `version_detection.py`: Comprehensive version detection framework
- `claude_desktop_ce_version_client.py`: Specialized client for Claude Desktop

## Debug Mode

To enable verbose logging for troubleshooting:

```python
import logging
logging.getLogger("server.cheatengine.claude_desktop").setLevel(logging.DEBUG)
```

## Known Issues

- Detection may fail if CE is launched after Claude Desktop has been running for a while
- Some antivirus software may interfere with process scanning
- Multiple Claude Desktop instances may complicate detection

## License

Same as the main project license.
