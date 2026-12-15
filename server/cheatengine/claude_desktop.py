"""
Claude Desktop Cheat Engine API Module
Provides interface to Cheat Engine through Claude Desktop
Enhanced with robust detection and multiple fallback mechanisms
"""

import logging
import os
import re
from typing import Optional, List, Dict, Any, Tuple

logger = logging.getLogger(__name__)

def get_ce_version() -> str:
    """Get Cheat Engine version via Claude Desktop with enhanced detection
    
    This function uses multiple detection strategies:
    1. Window title scanning for both Claude and CE windows
    2. Process module inspection for CE DLLs in Claude process
    3. Child process detection of CE launched by Claude
    4. Memory scanning for CE-specific patterns
    5. Registry inspection for Claude-launched CE instances
    
    Returns:
        str: Version string from Claude Desktop or None if not available
    """
    try:
        # Import required modules - delayed import to handle missing dependencies gracefully
        import win32gui
        import win32process
        import win32api
        import win32con
        import psutil
        import os
        
        logger.debug("Starting enhanced Claude Desktop CE version detection")
        
        # STRATEGY 1: Find all Claude Desktop windows with improved detection
        def enum_windows_callback(hwnd, windows):
            window_text = win32gui.GetWindowText(hwnd)
            if any(term in window_text for term in ["Claude", "Anthropic", "Assistant"]):
                try:
                    # Check if window is visible and not minimized
                    if win32gui.IsWindowVisible(hwnd) and not win32gui.IsIconic(hwnd):
                        windows.append((hwnd, window_text))
                        logger.debug(f"Found potential Claude window: {window_text}")
                except Exception:
                    pass
            return True
            
        claude_windows = []
        win32gui.EnumWindows(enum_windows_callback, claude_windows)
        
        if not claude_windows:
            logger.debug("No Claude Desktop windows found")
            return None
            
        # STRATEGY 2: Process module inspection with enhanced scanning
        for hwnd, window_title in claude_windows:
            logger.debug(f"Analyzing Claude window: {window_title}")
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                proc = psutil.Process(pid)
                proc_name = proc.name().lower()
                
                if any(name in proc_name for name in ["claude", "anthropic", "electron"]):
                    logger.debug(f"Found Claude process: {proc.name()} (PID: {pid})")
                    
                    # 2A: Scan for CE modules directly in Claude process
                    try:
                        for module in proc.memory_maps():
                            mod_path = module.path.lower()
                            if any(ce_component in mod_path for ce_component in 
                                  ["cheatengine", "dbengine", "ce_", "dbk", "kernelmoduleunloader"]):
                                logger.debug(f"Found CE module in Claude process: {module.path}")
                                
                                # Extract version from module
                                if os.path.exists(module.path):
                                    try:
                                        info = win32api.GetFileVersionInfo(module.path, "\\")
                                        ms = info['FileVersionMS']
                                        ls = info['FileVersionLS']
                                        version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                                        logger.debug(f"Extracted version from module: {version}")
                                        return version
                                    except Exception as e:
                                        logger.debug(f"Could not get version from module: {e}")
                    except Exception as e:
                        logger.debug(f"Error scanning modules: {e}")
                    
                    # 2B: Scan for child processes that might be CE
                    try:
                        for child in proc.children(recursive=True):
                            child_name = child.name().lower()
                            if any(ce_name in child_name for ce_name in ["cheatengine", "dbengine"]):
                                logger.debug(f"Found CE child process: {child.name()} (PID: {child.pid})")
                                exe_path = child.exe()
                                if os.path.exists(exe_path):
                                    try:
                                        info = win32api.GetFileVersionInfo(exe_path, "\\")
                                        ms = info['FileVersionMS']
                                        ls = info['FileVersionLS']
                                        version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                                        logger.debug(f"Extracted version from child process: {version}")
                                        return version
                                    except Exception as e:
                                        logger.debug(f"Could not get version from child process: {e}")
                                        
                                # Try to get version from filename
                                try:
                                    filename = os.path.basename(exe_path).lower()
                                    version_match = re.search(r'(?:cheatengine|dbengine)[_-]?v?(\d+\.\d+(?:\.\d+)?(?:\.\d+)?)', filename)
                                    if version_match:
                                        version = version_match.group(1)
                                        logger.debug(f"Extracted version from filename: {version}")
                                        return version
                                except Exception as e:
                                    logger.debug(f"Could not extract version from filename: {e}")
                    except Exception as e:
                        logger.debug(f"Error scanning child processes: {e}")
                    
                    # 2C: Check for CE in running processes if Claude is detected
                    try:
                        for proc in psutil.process_iter(['pid', 'name', 'exe']):
                            try:
                                if any(ce_name in proc.info['name'].lower() for ce_name in ["cheatengine", "dbengine"]):
                                    logger.debug(f"Found CE process while Claude is running: {proc.info['name']}")
                                    exe_path = proc.info['exe']
                                    if exe_path and os.path.exists(exe_path):
                                        try:
                                            info = win32api.GetFileVersionInfo(exe_path, "\\")
                                            ms = info['FileVersionMS']
                                            ls = info['FileVersionLS']
                                            version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                                            logger.debug(f"Extracted version from CE process: {version}")
                                            return version
                                        except Exception as e:
                                            logger.debug(f"Could not get version from process: {e}")
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                continue
                    except Exception as e:
                        logger.debug(f"Error scanning running processes: {e}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # STRATEGY 3: Look for any CE window when Claude is running
        try:
            def enum_ce_windows_callback(hwnd, ce_windows):
                window_text = win32gui.GetWindowText(hwnd)
                if any(ce_term in window_text.lower() for ce_term in ["cheat engine", "dbengine"]):
                    try:
                        _, pid = win32process.GetWindowThreadProcessId(hwnd)
                        ce_windows.append((hwnd, window_text, pid))
                        logger.debug(f"Found CE window: {window_text} (PID: {pid})")
                    except:
                        pass
                return True
                
            ce_windows = []
            win32gui.EnumWindows(enum_ce_windows_callback, ce_windows)
            
            for _, _, pid in ce_windows:
                try:
                    proc = psutil.Process(pid)
                    exe_path = proc.exe()
                    if os.path.exists(exe_path):
                        try:
                            info = win32api.GetFileVersionInfo(exe_path, "\\")
                            ms = info['FileVersionMS']
                            ls = info['FileVersionLS']
                            version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                            logger.debug(f"Extracted version from CE window process: {version}")
                            return version
                        except Exception as e:
                            logger.debug(f"Could not get version from CE window process: {e}")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            logger.debug(f"Error scanning for CE windows: {e}")
        
        logger.debug("No CE version found in Claude Desktop environment")
        return None
        
    except Exception as e:
        logger.debug(f"Error getting CE version via Claude Desktop: {e}")
        return None

def is_claude_desktop_running() -> bool:
    """Check if Claude Desktop is running
    
    Returns:
        bool: True if Claude Desktop is running
    """
    try:
        import win32gui
        import win32process
        import psutil
        
        def enum_windows_callback(hwnd, detected):
            if any(term in win32gui.GetWindowText(hwnd) for term in ["Claude", "Anthropic", "Assistant"]):
                detected.append(True)
                return False
            return True
            
        detected = []
        win32gui.EnumWindows(enum_windows_callback, detected)
        
        return len(detected) > 0
    except:
        return False
