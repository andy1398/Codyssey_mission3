# 사용자 입력 처리 & 예외 처리 (재입력 유도 로직)
#행 수/열 수 불일치, 숫자 파싱 실패 시 안내 문구를 출력하고 재입력을 유도해야 한다.
#예: “입력 형식 오류: 각 줄에 3개의 숫자를 공백으로 구분해 입력하세요.”

# 사용자 입력 처리 & 예외 처리 (재입력 유도 로직)
# 행 수/열 수 불일치, 숫자 파싱 실패 시 안내 문구를 출력하고 재입력을 유도해야 한다.
# 예: “입력 형식 오류: 각 줄에 3개의 숫자를 공백으로 구분해 입력하세요.”

class Handler:
    
    @staticmethod
    def except_row(arr: list, expected_n: int = 3) -> bool:
        """행(줄) 수가 expected_n개인지 검증"""
        return len(arr) == expected_n

    @staticmethod
    def except_col(row_list: list, expected_n: int = 3) -> bool:
        """한 행의 열(요소) 개수가 expected_n개인지 검증"""
        return len(row_list) == expected_n

    @staticmethod
    def except_Parsing(part_str: str) -> float:
        """문자열을 숫자(float)로 변환 가능할지 검증 및 파싱"""
        return float(part_str)

    @staticmethod
    def except_reinput(msg: str = None):
        """재입력 안내 문구 출력"""
        if msg:
            print(f"입력 형식 오류: {msg}")
        else:
            print("입력 형식 오류: 각 줄에 3개의 숫자를 공백으로 구분해 입력하세요.")
        print("다시 입력해 주세요:\n")
    
    @classmethod
    def except_array_format(cls, matrix: list, expected_n: int = None) -> bool:
        """
        [배열 입력 형식 통합 검증]
        1. 2차원 리스트 형태인가?
        2. 모든 행의 열 개수가 동일한 정방행렬인가?
        3. 모든 원소가 수치형 데이터인가?
        4. (선택) 지정된 크기 N x N과 일치하는가?
        """
        # 1. 빈 데이터 및 2차원 배열 여부 검증
        if not isinstance(matrix, list) or len(matrix) == 0:
            raise ValueError("입력 데이터가 올바른 배열 형태가 아닙니다.")

        rows = len(matrix)
        
        # 크기 N 지정 시 행 개수 체크
        if expected_n is not None and rows != expected_n:
            raise ValueError(f"행 개수가 {expected_n}개가 아닙니다. (현재: {rows}개)")

        # 2. 각 행의 구조 및 열 개수 일치 검증
        for r_idx, row in enumerate(matrix):
            if not isinstance(row, list):
                raise ValueError(f"{r_idx}번째 행이 리스트 형태가 아닙니다.")
            
            # 모든 행의 열 개수가 첫 번째 행의 열 개수(rows)와 동일한지 (N x N 체크)
            if len(row) != rows:
                raise ValueError(f"행렬 형식이 올바르지 않습니다. ({r_idx}번째 행의 열 개수 불일치)")

            # 3. 원소 타입 검증
            for c_idx, val in enumerate(row):
                if not isinstance(val, (int, float)):
                    raise ValueError(f"({r_idx}, {c_idx}) 위치의 원소가 숫자가 아닙니다.")

        return True
    
    @classmethod
    def get_nXn_input(cls, prompt_msg: str, n: int) -> list[list[float]]:
        """
        사용자로부터 nXn 배열을 받아 입력 형식 및 세부 예외를 검증하고 재입력을 유도
        """
        print(prompt_msg)
        
        while True:
            matrix = []
            parse_error = False
            
            for _ in range(n):
                line = input().strip()
                parts = line.split()
                
                # 1. 열 개수 1차 검증
                if not cls.except_col(parts, expected_n=n):
                    parse_error = True
                    break
                
                # 2. 수치 파싱
                try:
                    row_data = [cls.except_Parsing(p) for p in parts]
                    matrix.append(row_data)
                except ValueError:
                    parse_error = True
                    break
            
            # 3. 2차: 배열의 전체 형식 검증 (except_array_format)
            try:
                if parse_error:
                    raise ValueError(f"각 줄에 {n}개의 숫자를 공백으로 구분해야 합니다.")
                
                # nXn 배열 형식 완벽 검증
                cls.except_array_format(matrix, expected_n=n)
                return matrix  # 모든 형식 검증 통과 시 반환
                
            except ValueError as e:
                cls.except_reinput(str(e))