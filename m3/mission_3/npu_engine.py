#MAC 연산, 부동소수점 오차(epsilon) 기반 점수 판정

from models import MatrixData

class NPUEngine:
    """
    MAC(Multiply-Accumulate) 연산 및 점수 비교 판정 알고리즘을 수행하는 NPU 엔진 클래스
    """
    # 허용 오차 (Epsilon) 설정
    EPSILON = 1e-9

    @staticmethod
    def mac_2d(pattern: MatrixData, filter_data: MatrixData) -> float:
        """
        [기본 과제] 2차원 리스트 기반 MAC 연산
        - 외부 라이브러리(NumPy 등) 없이 이중 반복문으로 구현
        - Score = Sum(Pattern[i][j] * Filter[i][j])
        """
        rows = pattern.rows
        cols = pattern.cols
        score = 0.0

        for r in range(rows):
            for c in range(cols):
                # 위치별 곱셈 및 누적 가산 (MAC)
                score += pattern.get_value(r, c) * filter_data.get_value(r, c)

        return score

    @staticmethod
    def mac_1d(pattern_flat: list[float], filter_flat: list[float]) -> float:
        """
        [보너스 과제] 1차원 리스트 기반 MAC 연산 (최적화)
        - 1차원 배열(길이 N²)의 연속 메모리 접근을 통한 단순화
        """
        score = 0.0
        size = len(pattern_flat)
        
        for i in range(size):
            score += pattern_flat[i] * filter_flat[i]

        return score

    @classmethod
    def judge_scores(cls, score_a: float, score_b: float, label_a: str = "Cross", label_b: str = "X") -> str:
        """
        두 필터의 점수를 비교하여 최종 판정 결과를 반환합니다.
        - |score_a - score_b| < 1e-9 인 경우 동점(UNDECIDED) 처리
        - 그렇지 않은 경우 점수가 더 높은 필터의 라벨을 반환
        """
        diff = abs(score_a - score_b)

        # 부동소수점 허용오차(epsilon) 비교 정책 적용
        if diff < cls.EPSILON:
            return "UNDECIDED"

        return label_a if score_a > score_b else label_b

    @classmethod
    def evaluate_case(cls, pattern: MatrixData, filter_cross: MatrixData, filter_x: MatrixData) -> tuple[float, float, str]:
        """
        하나의 패턴에 대해 Cross 필터와 X 필터 각각 MAC 연산을 수행하고 판정 결과를 반환
        
        [반환값]
        (score_cross, score_x, prediction_label)
        """
        score_cross = cls.mac_2d(pattern, filter_cross)
        score_x = cls.mac_2d(pattern, filter_x)
        
        prediction = cls.judge_scores(score_cross, score_x, label_a="Cross", label_b="X")

        return score_cross, score_x, prediction