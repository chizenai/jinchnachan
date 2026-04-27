import os
import sys
import win32com.client
from pathlib import Path


def create_shortcut():
    desktop_path = Path.home() / "Desktop"
    
    game_dir = Path(__file__).parent.absolute()
    batch_file = game_dir / "启动游戏.bat"
    main_file = game_dir / "main.py"
    
    if not batch_file.exists() and not main_file.exists():
        print("错误：找不到游戏启动文件！")
        return False
    
    shortcut_name = "勇者传说 - 横版闯关.lnk"
    shortcut_path = desktop_path / shortcut_name
    
    try:
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortcut(str(shortcut_path))
        
        if batch_file.exists():
            shortcut.TargetPath = str(batch_file)
        else:
            shortcut.TargetPath = sys.executable
            shortcut.Arguments = f'"{main_file}"'
        
        shortcut.WorkingDirectory = str(game_dir)
        shortcut.Description = "勇者传说 - 横版闯关冒险游戏"
        shortcut.IconLocation = str(game_dir)
        
        shortcut.Save()
        
        print(f"✓ 快捷方式已创建到桌面: {shortcut_name}")
        print(f"  位置: {shortcut_path}")
        print("\n现在你可以双击桌面上的快捷方式来启动游戏了！")
        return True
        
    except ImportError:
        print("提示：需要安装 pywin32 来创建快捷方式")
        print("正在尝试手动创建...")
        
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pywin32", "-q"])
            
            import win32com.client
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut = shell.CreateShortcut(str(shortcut_path))
            
            if batch_file.exists():
                shortcut.TargetPath = str(batch_file)
            else:
                shortcut.TargetPath = sys.executable
                shortcut.Arguments = f'"{main_file}"'
            
            shortcut.WorkingDirectory = str(game_dir)
            shortcut.Description = "勇者传说 - 横版闯关冒险游戏"
            shortcut.Save()
            
            print(f"✓ 快捷方式已创建到桌面: {shortcut_name}")
            return True
            
        except Exception as e:
            print(f"创建快捷方式失败: {e}")
            print("\n手动启动游戏的方法：")
            print(f"1. 打开文件夹: {game_dir}")
            print(f"2. 双击运行: 启动游戏.bat 或 main.py")
            return False
    
    except Exception as e:
        print(f"创建快捷方式时发生错误: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("      勇者传说 - 创建桌面快捷方式")
    print("=" * 50)
    print()
    
    try:
        import win32com.client
        has_win32 = True
    except ImportError:
        has_win32 = False
        print("检测到缺少 pywin32 库，将尝试自动安装...")
        print()
    
    success = create_shortcut()
    
    print()
    print("=" * 50)
    if success:
        print("完成！双击桌面上的快捷方式即可开始游戏！")
    else:
        print("请手动运行游戏文件夹中的 '启动游戏.bat'")
    print("=" * 50)
    print()
    
    input("按回车键退出...")
