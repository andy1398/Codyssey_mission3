# N×N 필터 및 패턴 데이터 구조 (데이터 정의 및 검증)
from input_handler import Handler

class Pattern:
    
    def __init__(self):
        
        size=int(input())
        self.matrix=[]
        for i in range(size):  # 1단계: 행의 개수만큼 루프
            user_input = input(...)  # 2단계: "1 2 3 4 5" 입력받기
#입력은 핸들러에서 !            
            split_data = user_input.split()  # 2단계: ["1", "2", "3", "4", "5"] 쪼개기
            # 3~4단계: 정수로 변환하면서 메모리에 새 1차원 리스트 할당
            new_row = list(map(int, split_data))  # [1, 2, 3, 4, 5]
            self.matrix.append(new_row)
        self.filter=[]
        
    """사용자에서 어떤 배열의 크기를 받을건지 입력 받음. n*n 배열
    그에 따라 n*n 크기의 배열을 사용자에게 입력 받음
    pilter[]은 json에서 데이터를 읽어올때 초기화를 해줄거임. 아직 json 관련 파일 작성 안함"""
        
    def matrix_down(self,arr:list[list[float]]):
        row=len(arr)
        col=len(arr[0]) if row > 0 else 0
        for a in range(row):
            for b in range(col):
                self.DownMatrix=arr[row][col]
        return self
    """arr은 self.matrix로 생성자에서 초기화된 값
    이를 matix_down()에서 차원을 하나 낮춘 DownMatrix[]로 만듬"""