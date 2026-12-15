def get_ce_version_claude_desktop() -> Optional[str]:
    """Get Cheat Engine version from Claude Desktop if available
    
    Returns:
        Optional[str]: Version string or None if not found/available
    """
    try:
        import win32gui
        import win32process
        import psutil
        import win32api
        import os
        
        def enum_windows_callback(hwnd, windows):
            if "Claude" in win32gui.GetWindowText(hwnd):
                windows.append(hwnd)
            return True
            
        claude_windows = []
        win32gui.EnumWindows(enum_windows_callback, claude_windows)
        
        if not claude_windows:
            return None
            
        # Check each Claude window
        for hwnd in claude_windows:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            try:
                proc = psutil.Process(pid)
                if "claude" in proc.name().lower():
                    # Check for Cheat Engine process
                    for proc in psutil.process_iter(['pid', 'name', 'exe']):
                        try:
                            if any(name in proc.info['name'].lower() 
                                  for name in ['cheatengine', 'dbengine']):
                                exe_path = proc.info['exe']
                                if exe_path and os.path.exists(exe_path):
                                    # Get version from executable
                                    info = win32api.GetFileVersionInfo(exe_path, "\\")
                                    ms = info['FileVersionMS']
                                    ls = info['FileVersionLS']
                                    return f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            continue
                    
                    # Alternative: Look for CE in process modules
                    for module in proc.memory_maps():
                        if "cheatengine" in module.path.lower() or "dbengine" in module.path.lower():
                            file_path = module.path
                            if os.path.exists(file_path):
                                try:
                                    info = win32api.GetFileVersionInfo(file_path, "\\")
                                    ms = info['FileVersionMS']
                                    ls = info['FileVersionLS']
                                    return f"{win32api.HIWORD(ms)}.{win32api.LOWORD(ms)}.{win32api.HIWORD(ls)}.{win32api.LOWORD(ls)}"
                                except:
                                    pass
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return None
        
    except Exception as e:
        logger.debug(f"Error getting CE version via Claude Desktop: {e}")
        return None
