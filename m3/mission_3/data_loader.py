# JSON 로드, N 추출, 스키마 검증, 라벨 정규화

import json
from input_handler import Handler
from models import MatrixData

class DataLoader:
    """
    JSON 파일 로드, N 크기 추출, 스키마/배열 검증 및 라벨 정규화를 전담하는 클래스
    """

    @staticmethod
    def normalize_label(label: str) -> str:
        """
        다양한 라벨 표기('+', 'cross', 'x', 'X')를 표준 라벨('Cross' 또는 'X')로 정규화합니다.
        """
        if label is None:
            return "UNDECIDED"
        
        label_str = str(label).strip().lower()
        if label_str in ['+', 'cross']:
            return 'Cross'
        elif label_str in ['x']:
            return 'X'
        
        return label  # 규격 외 표기는 그대로 반환

    @classmethod
    def load_json_data(cls, file_path: str = "data.json") -> tuple[dict, dict]:
        """
        data.json 파일을 읽어 filters와 patterns 딕셔너리를 반환합니다.
        파일이 없거나 JSON 형식 에러 발생 시 예외를 던집니다.
        """
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            filters = data.get("filters", {})
            patterns = data.get("patterns", {})
            
            if not filters or not patterns:
                raise ValueError("JSON 파일 내 filters 또는 patterns 데이터가 비어 있습니다.")
                
            return filters, patterns
        except FileNotFoundError:
            raise FileNotFoundError(f"'{file_path}' 파일을 찾을 수 없습니다.")
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON 파싱 오류: {e}")

    @classmethod
    def parse_pattern_item(cls, pattern_key: str, pattern_info: dict, filters_raw: dict):
        """
        단일 패턴 케이스를 검증하고 정규화된 데이터를 추출합니다.
        
        [검증 및 처리 흐름]
        1. 키(pattern_key)에서 크기 N 추출 (예: 'size_13_1' -> 13)
        2. 해당하는 size_N 필터(Cross, X)가 존재해하는지 검증
        3. pattern_info 내 input(2차원 배열)과 expected 정규화
        4. Handler.except_array_format을 통한 패턴 및 필터의 N x N 크기 완벽 검증
        
        [반환값]
        성공 시: (True, N, pattern_obj, filter_cross_obj, filter_x_obj, expected_label)
        실패 시: (False, error_message)
        """
        # 1. 키에서 크기 N 추출 (예: 'size_5_1' -> parts=['size', '5', '1'])
        parts = pattern_key.split('_')
        if len(parts) < 2 or not parts[1].isdigit():
            return False, f"패턴 키 스키마 오류(크기 N 추출 불가: '{pattern_key}')"
        
        N = int(parts[1])
        size_key = f"size_{N}"

        # 2. 해당 크기 필터 존재 여부 검증
        if size_key not in filters_raw:
            return False, f"필터 미존재 오류('{size_key}' 필터를 찾을 수 없음)"

        curr_filters = filters_raw[size_key]
        raw_filter_cross = curr_filters.get("cross")
        raw_filter_x = curr_filters.get("x")

        if raw_filter_cross is None or raw_filter_x is None:
            return False, f"필터 구성 오류('{size_key}' 하위에 cross 또는 x 필터 누락)"

        # 3. 패턴 입력 및 정답 라벨 파싱/정규화
        raw_input = pattern_info.get("input")
        raw_expected = pattern_info.get("expected")

        if raw_input is None:
            return False, "패턴 데이터 누락('input' 항목 없음)"

        expected_label = cls.normalize_label(raw_expected)

        # 4. Handler를 이용한 배열 및 N x N 크기 검증
        try:
            Handler.except_array_format(raw_input, expected_n=N)
            Handler.except_array_format(raw_filter_cross, expected_n=N)
            Handler.except_array_format(raw_filter_x, expected_n=N)
        except ValueError as err:
            return False, f"크기/형식 불일치 오류 ({err})"

        # 5. 검증 통과 시 MatrixData 객체로 변환하여 반환
        pattern_obj = MatrixData(raw_input, label=expected_label)
        filter_cross_obj = MatrixData(raw_filter_cross, label="Cross")
        filter_x_obj = MatrixData(raw_filter_x, label="X")

        return True, (N, pattern_obj, filter_cross_obj, filter_x_obj, expected_label)