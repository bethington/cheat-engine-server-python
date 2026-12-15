"""
Cheat Engine Version Detection Module
Provides various methods to detect and extract Cheat Engine version
"""

import os
import re
import logging
import ctypes
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

def get_version_from_pe(file_path: str) -> Optional[str]:
    """Get version from PE header using ctypes
    
    Args:
        file_path: Path to the executable
        
    Returns:
        Optional[str]: Version string or None if not found
    """
    try:
        # Structure for version info
        class VS_FIXEDFILEINFO(ctypes.Structure):
            _fields_ = [
                ('dwSignature', ctypes.c_ulong),
                ('dwStrucVersion', ctypes.c_ulong),
                ('dwFileVersionMS', ctypes.c_ulong),
                ('dwFileVersionLS', ctypes.c_ulong),
                ('dwProductVersionMS', ctypes.c_ulong),
                ('dwProductVersionLS', ctypes.c_ulong),
                ('dwFileFlagsMask', ctypes.c_ulong),
                ('dwFileFlags', ctypes.c_ulong),
                ('dwFileOS', ctypes.c_ulong),
                ('dwFileType', ctypes.c_ulong),
                ('dwFileSubtype', ctypes.c_ulong),
                ('dwFileDateMS', ctypes.c_ulong),
                ('dwFileDateLS', ctypes.c_ulong)
            ]
            
        # Get version info size
        size = ctypes.windll.version.GetFileVersionInfoSizeW(file_path, None)
        if not size:
            return None
            
        # Read version info
        buffer = ctypes.create_string_buffer(size)
        if not ctypes.windll.version.GetFileVersionInfoW(file_path, 0, size, buffer):
            return None
            
        # Get fixed file info
        pvi = ctypes.c_void_p()
        l = ctypes.c_uint()
        if not ctypes.windll.version.VerQueryValueW(buffer, '\\', ctypes.byref(pvi), ctypes.byref(l)):
            return None
            
        # Convert to version info structure
        vi = ctypes.cast(pvi, ctypes.POINTER(VS_FIXEDFILEINFO)).contents
        
        # Extract version numbers
        ms = vi.dwFileVersionMS
        ls = vi.dwFileVersionLS
        
        version = f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
        return version if version != "0.0.0.0" else None
        
    except Exception as e:
        logger.debug(f"Error getting version from PE: {e}")
        return None

def get_version_from_registry(reg_paths: List[Tuple[Any, str]] = None) -> Optional[str]:
    """Get version from Windows registry
    
    Args:
        reg_paths: List of (key, path) tuples to check
        
    Returns:
        Optional[str]: Version string or None if not found
    """
    import winreg
    
    if reg_paths is None:
        reg_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Cheat Engine"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Cheat Engine"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Cheat Engine"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\CheatEngine"),
        ]
    
    try:
        for reg_hkey, reg_path in reg_paths:
            try:
                with winreg.OpenKey(reg_hkey, reg_path) as key:
                    # Try different value names
                    for value_name in ["DisplayVersion", "Version", "CurrentVersion"]:
                        try:
                            version, _ = winreg.QueryValueEx(key, value_name)
                            if version and version != "0.0.0.0":
                                return version
                        except FileNotFoundError:
                            continue
            except FileNotFoundError:
                continue
            except Exception as e:
                logger.debug(f"Error reading registry key {reg_path}: {e}")
                
        return None
        
    except Exception as e:
        logger.debug(f"Error accessing registry: {e}")
        return None

def get_version_from_win32(file_path: str) -> Optional[str]:
    """Get version using win32api
    
    Args:
        file_path: Path to the executable
        
    Returns:
        Optional[str]: Version string or None if not found
    """
    try:
        import win32api
        
        info = win32api.GetFileVersionInfo(file_path, "\\")
        ms = info['FileVersionMS']
        ls = info['FileVersionLS']
        
        # Try product version first
        try:
            trans = win32api.GetFileVersionInfo(file_path, "\\VarFileInfo\\Translation")
            if trans:
                lang, codepage = trans[0]
                version = win32api.GetFileVersionInfo(
                    file_path,
                    f"\\StringFileInfo\\{lang:04x}{codepage:04x}\\ProductVersion"
                )
                if version and version != "0.0.0.0":
                    return version
        except:
            pass
            
        # Fall back to file version
        version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
        return version if version != "0.0.0.0" else None
        
    except Exception as e:
        logger.debug(f"Error getting version via win32api: {e}")
        return None

def get_version_from_filename(file_path: str) -> Optional[str]:
    """Extract version from filename using regex patterns
    
    Args:
        file_path: Path to analyze
        
    Returns:
        Optional[str]: Version string or None if not found
    """
    try:
        filename = os.path.basename(file_path).lower()
        
        patterns = [
            r'(?:cheatengine|dbengine)[_-]?v?(\d+\.\d+(?:\.\d+)?(?:\.\d+)?)',
            r'(?:ce|db)[_-]?v?(\d+\.\d+(?:\.\d+)?(?:\.\d+)?)',
            r'v?(\d+\.\d+(?:\.\d+)?(?:\.\d+)?)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                version = match.group(1)
                # Validate version format
                if re.match(r'^\d+\.\d+(?:\.\d+)*$', version):
                    return version
                
        return None
        
    except Exception as e:
        logger.debug(f"Error extracting version from filename: {e}")
        return None

def get_version_from_running_process() -> Optional[str]:
    """Get version by finding running Cheat Engine process
    
    Returns:
        Optional[str]: Version string or None if not found
    """
    try:
        import psutil
        
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                if any(name in proc.info['name'].lower() 
                      for name in ['cheatengine', 'dbengine']):
                    exe_path = proc.info['exe']
                    if exe_path and os.path.exists(exe_path):
                        # Try each version detection method
                        version = (
                            get_version_from_win32(exe_path) or
                            get_version_from_pe(exe_path) or
                            get_version_from_filename(exe_path)
                        )
                        if version:
                            return version
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return None
        
    except Exception as e:
        logger.debug(f"Error getting version from running process: {e}")
        return None

def get_version_from_claude_desktop() -> Optional[str]:
    """Get version from Claude Desktop environment if available
    
    Returns:
        Optional[str]: Version string or None if not found
    """
    try:
        # Import Claude Desktop module
        from . import claude_desktop
        
        # Use the enhanced Claude Desktop detection
        version = claude_desktop.get_ce_version()
        
        if version:
            logger.debug(f"Found CE version via Claude Desktop: {version}")
            return version
            
        # If no version was found but Claude Desktop is running, try other detection methods
        if claude_desktop.is_claude_desktop_running():
            logger.debug("Claude Desktop is running, but no CE version detected directly")
            
            # Try generic process detection but with Claude Desktop context
            import psutil
            
            # Look for CE in all running processes
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    if any(name in proc.info['name'].lower() 
                          for name in ['cheatengine', 'dbengine']):
                        # Try getting version from process
                        exe_path = proc.info['exe']
                        if exe_path:
                            version = (
                                get_version_from_win32(exe_path) or
                                get_version_from_pe(exe_path) or
                                get_version_from_filename(exe_path)
                            )
                            if version:
                                logger.debug(f"Found CE version from process in Claude Desktop context: {version}")
                                return version
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        
        return None
        
    except ImportError as e:
        logger.debug(f"Claude Desktop module not available: {e}")
        # Fall back to direct detection if Claude Desktop module is not available
        try:
            import win32gui
            import win32process
            import psutil
            import win32api
            import os
            
            logger.debug("Falling back to direct Claude Desktop detection")
            
            def enum_windows_callback(hwnd, windows):
                if "Claude" in win32gui.GetWindowText(hwnd):
                    windows.append(hwnd)
                return True
                
            # Find Claude windows
            claude_windows = []
            win32gui.EnumWindows(enum_windows_callback, claude_windows)
            
            if not claude_windows:
                return None
                
            # Check each Claude process
            for hwnd in claude_windows:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                try:
                    proc = psutil.Process(pid)
                    if "claude" in proc.name().lower():
                        # Look for CE in modules
                        for module in proc.memory_maps():
                            if any(name in module.path.lower() 
                                for name in ['cheatengine', 'dbengine']):
                                file_path = module.path
                                if os.path.exists(file_path):
                                    try:
                                        info = win32api.GetFileVersionInfo(file_path, "\\")
                                        ms = info['FileVersionMS']
                                        ls = info['FileVersionLS']
                                        version = f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                                        logger.debug(f"Found CE version from module in Claude Desktop: {version}")
                                        return version
                                    except Exception:
                                        pass
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return None
            
        except Exception as e:
            logger.debug(f"Error in fallback Claude Desktop detection: {e}")
            return None
    
    except Exception as e:
        logger.debug(f"Error getting version from Claude Desktop: {e}")
        return None

def get_comprehensive_version_info(file_path: str = None) -> Dict[str, Any]:
    """Get comprehensive version information using all available methods
    
    Args:
        file_path: Optional path to CE executable
        
    Returns:
        Dict with version information from all methods
    """
    info = {
        'version': None,
        'detection_method': None,
        'all_methods': {}
    }
    
    # Try Claude Desktop first
    version = get_version_from_claude_desktop()
    if version:
        info['version'] = version
        info['detection_method'] = 'claude_desktop'
        info['all_methods']['claude_desktop'] = version
    
    # Try running process
    version = get_version_from_running_process()
    if version:
        if not info['version']:
            info['version'] = version
            info['detection_method'] = 'running_process'
        info['all_methods']['running_process'] = version
    
    # Try file if provided
    if file_path:
        # Win32 API
        version = get_version_from_win32(file_path)
        if version:
            if not info['version']:
                info['version'] = version
                info['detection_method'] = 'win32api'
            info['all_methods']['win32api'] = version
            
        # PE header
        version = get_version_from_pe(file_path)
        if version:
            if not info['version']:
                info['version'] = version
                info['detection_method'] = 'pe_header'
            info['all_methods']['pe_header'] = version
            
        # Filename
        version = get_version_from_filename(file_path)
        if version:
            if not info['version']:
                info['version'] = version
                info['detection_method'] = 'filename'
            info['all_methods']['filename'] = version
    
    # Try registry
    version = get_version_from_registry()
    if version:
        if not info['version']:
            info['version'] = version
            info['detection_method'] = 'registry'
        info['all_methods']['registry'] = version
    
    return info
