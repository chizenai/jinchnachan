import msvcrt
import time
import sys

print("测试 msvcrt 键盘输入...")
print("按任意键测试，按 ESC 退出")
sys.stdout.flush()

while True:
    if msvcrt.kbhit():
        key = msvcrt.getch()
        print(f"检测到按键: {key}")
        sys.stdout.flush()
        if key == b'\x1b':  # ESC
            break
    time.sleep(0.1)

print("测试结束")