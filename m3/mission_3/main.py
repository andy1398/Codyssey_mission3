
from runner import Runner

def main():
    print("=== Mini NPU Simulator ===")
    print("\n[모드 선택]")
    print("1. 사용자 입력 (3x3)")
    print("2. data.json 분석")
    
    choice = input("선택: ").strip()
    if choice == '1':
        Runner.run_mode_1()
    elif choice == '2':
        Runner.run_mode_2()
    else:
        print("올바른 모드를 선택하세요 (1 또는 2).")

if __name__ == "__main__":
    main()