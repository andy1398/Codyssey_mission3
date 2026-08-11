#모드 1, 모드 2 흐름 제어 및 성능 측정 (I/O 분리)

import time
from models import MatrixData
from input_handler import Handler
from data_loader import DataLoader
from npu_engine import NPUEngine

class Runner:
    """
    Mini NPU 시뮬레이터의 실행 흐름 제어, I/O 분리 성능 측정,
    결과 출력을 담당하는 클래스
    """

    @classmethod
    def run_mode_1(cls):
        """
        모드 1: 사용자 입력 (3x3)
        - 3x3 필터 A, B 및 패턴 콘솔 입력 받아 저장
        - pure MAC 연산 구간(10회) 시간 측정 (I/O 제외)
        - 판정 결과 출력
        """
        print("\n#----------------------------------------")
        print("# [1] 필터 입력 (3x3)")
        print("#----------------------------------------")
        raw_filter_a = Handler.get_nXn_input("필터 A (3줄 입력, 공백 구분):", n=3)
        raw_filter_b = Handler.get_nXn_input("필터 B (3줄 입력, 공백 구분):", n=3)

        print("\n#----------------------------------------")
        print("# [2] 패턴 입력 (3x3)")
        print("#----------------------------------------")
        raw_pattern = Handler.get_nXn_input("패턴 (3줄 입력, 공백 구분):", n=3)

        # MatrixData 객체 생성 (I/O 구간 외부에서 완료)
        filter_a = MatrixData(raw_filter_a, label="A")
        filter_b = MatrixData(raw_filter_b, label="B")
        pattern = MatrixData(raw_pattern)

        # Pure MAC 연산 시간 측정 (10회 반복 측정, I/O 전면 제외)
        iterations = 10
        start_time = time.perf_counter()
        for _ in range(iterations):
            score_a = NPUEngine.mac_2d(pattern, filter_a)
            score_b = NPUEngine.mac_2d(pattern, filter_b)
        end_time = time.perf_counter()

        avg_time_ms = ((end_time - start_time) / iterations) * 1000.0
        prediction = NPUEngine.judge_scores(score_a, score_b, label_a="A", label_b="B")

        print("\n#----------------------------------------")
        print("# [3] MAC 결과")
        print("#----------------------------------------")
        print(f"A 점수: {score_a}")
        print(f"B 점수: {score_b}")
        print(f"연산 시간(평균/{iterations}회): {avg_time_ms:.4f} ms")

        if prediction == "UNDECIDED":
            print("판정: 판정 불가 (|A-B| < 1e-9)")
        else:
            print(f"판정: {prediction}")

        # 모드 1 성능 분석 표 (3x3)
        print("\n#----------------------------------------")
        print("# [4] 성능 분석 (평균/10회)")
        print("#----------------------------------------")
        print(f"{'크기':<10} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<12}")
        print("-" * 40)
        print(f"{'3×3':<10} {avg_time_ms:<15.4f} {9:<12}")

    @classmethod
    def run_mode_2(cls):
        """
        모드 2: data.json 분석
        - 필터 로드, 패턴 로드/검증
        - MAC 연산/판정/PASS-FAIL 출력
        - 크기별 성능 분석 표 출력 (3x3, 5x5, 13x13, 25x25)
        - 최종 결과 요약 출력
        """
        # 1. 파일 로드
        try:
            filters_raw, patterns_raw = DataLoader.load_json_data("data.json")
        except Exception as e:
            print(f"\ndata.json 로드 실패: {e}")
            return

        print("\n#----------------------------------------")
        print("# [1] 필터 로드")
        print("#----------------------------------------")
        for size_key in filters_raw.keys():
            print(f"✓ {size_key:<8} 필터 로드 완료 (Cross, X)")

        print("\n#----------------------------------------")
        print("# [2] 패턴 분석 (라벨 정규화 적용)")
        print("#----------------------------------------")

        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        fail_details = []

        for pattern_key, pattern_info in patterns_raw.items():
            total_tests += 1
            print(f"--- {pattern_key} ---")

            # DataLoader를 통한 파싱, 스키마/크기 검증 및 라벨 정규화
            success, result = DataLoader.parse_pattern_item(pattern_key, pattern_info, filters_raw)

            if not success:
                # 검증 실패 시 프로그램 중단 없이 케이스 단위 FAIL 처리
                fail_reason = result
                print(f"판정: FAIL ({fail_reason})")
                failed_tests += 1
                fail_details.append((pattern_key, fail_reason))
                continue

            # 검증 통과 데이터 언팩
            N, pattern_obj, filter_cross_obj, filter_x_obj, expected_label = result

            # MAC 연산 및 판정
            score_cross, score_x, prediction = NPUEngine.evaluate_case(
                pattern_obj, filter_cross_obj, filter_x_obj
            )

            print(f"Cross 점수: {score_cross}")
            print(f"X 점수: {score_x}")

            if prediction == expected_label:
                print(f"판정: {prediction} | expected: {expected_label} | PASS")
                passed_tests += 1
            else:
                if prediction == "UNDECIDED":
                    fail_reason = "동점(UNDECIDED) 처리 규칙에 따라 FAIL"
                else:
                    fail_reason = f"불일치 (예측: {prediction}, 기댓값: {expected_label})"
                
                print(f"판정: {prediction} | expected: {expected_label} | FAIL ({fail_reason})")
                failed_tests += 1
                fail_details.append((pattern_key, fail_reason))

        # 3. 크기별 성능 분석 (3x3, 5x5, 13x13, 25x25)
        cls._print_performance_report()

        # 4. 결과 요약 출력
        print("\n#----------------------------------------")
        print("# [4] 결과 요약")
        print("#----------------------------------------")
        print(f"총 테스트: {total_tests}개")
        print(f"통과: {passed_tests}개")
        print(f"실패: {failed_tests}개")

        if failed_tests > 0:
            print("\n실패 케이스:")
            for k, reason in fail_details:
                print(f"- {k}: {reason}")
        else:
            print("\n모든 테스트 케이스를 통과하였습니다 (0 FAIL).")

    @classmethod
    def _print_performance_report(cls):
        """
        크기별(3x3, 5x5, 13x13, 25x25) MAC 연산 속도 측정 및 표 출력
        I/O 시간을 완전 배제하고 순수 MAC 연산 구간만 10회 측정
        """
        print("\n#----------------------------------------")
        print("# [3] 성능 분석 (평균/10회)")
        print("#----------------------------------------")
        print(f"{'크기':<10} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<12}")
        print("-" * 40)

        sizes = [3, 5, 13, 25]
        iterations = 10

        for N in sizes:
            # dummy 더미 데이터를 미리 메모리에 생성 (I/O 및 객체 생성 시간을 측정에서 전면 제외)
            dummy_matrix_p = [[1.0] * N for _ in range(N)]
            dummy_matrix_f = [[1.0] * N for _ in range(N)]
            pat = MatrixData(dummy_matrix_p)
            flt = MatrixData(dummy_matrix_f)

            # Pure MAC 연산 구간 시간 측정
            start_t = time.perf_counter()
            for _ in range(iterations):
                _ = NPUEngine.mac_2d(pat, flt)
            end_t = time.perf_counter()

            avg_ms = ((end_t - start_t) / iterations) * 1000.0
            op_count = N * N
            print(f"{f'{N}×{N}':<10} {avg_ms:<15.4f} {op_count:<12}")