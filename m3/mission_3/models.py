# N×N 필터 및 패턴 데이터 구조 (데이터 정의 및 검증)
from input_handler import Handler

class MatrixData:
    """
    N×N 크기의 패턴 및 필터를 저장하고 다루는 데이터 모델 클래스
    """
    def __init__(self, data: list[list[float]], label: str = None):
        self.matrix = data
        self.label = label
        self.rows = len(data) if data else 0
        self.cols = len(data[0]) if self.rows > 0 and data[0] else 0

    def to_flat(self) -> list[float]:
        """
        [보너스 과제] 2차원 배열을 1차원 배열(길이 N²)로 변환 (Flat Indexing)
        """
        flat_list = []
        for r in range(self.rows):
            for c in range(self.cols):
                flat_list.append(float(self.matrix[r][c]))
        return flat_list

    def get_value(self, r: int, c: int) -> float:
        """특정 위치의 값 읽기"""
        return float(self.matrix[r][c])