# 1. 프로젝트 개요
목적: SW/HW 경계 관점에서 AI 칩(NPU)의 핵심 연산 단위인 MAC(Multiply-Accumulate, 곱셈-누적) 연산기를 파이썬으로 모방 구현하고, 입력 패턴과 필터(Cross, X) 간의 유사도를 측정·판정하는 시뮬레이터 구축
주요 기능:
모드 1: 사용자 인터랙티브 3×3 콘솔 입력을 통한 수치 검증 및 유사도 판정
모드 2: data.json 기반의 다중 크기(5×5,13×13,25×25) 필터 및 패턴 파싱, 정규화, 자동화 테스트
성능 분석: I/O(입출력) 처리 시간을 배제한 순수 MAC 연산 시간 측정
설계 원칙: 외부 라이브러리(NumPy 등) 사용 없이 표준 파이썬으로 순수 루프 MAC 연산 구현, 객체 지향 모듈화 구조 적용

# 2. 실행 방법 
python3 main.py

# 3. 구현 방법 및 시간 복잡도
models.py (MatrixData): N×N 2차원 리스트 데이터 모델 클래스 (행/열 크기, 데이터 접근 캡슐화)
input_handler.py (Handler): 콘솔 입력의 행/열 개수, 수치 변환 가능 여부, 정방행렬 구조 검증 및 재입력 제어
data_loader.py (DataLoader): JSON 로드, 키에서 크기 N 분리 추출(split('_')), 라벨 정규화('+', 'cross' → 'Cross'), 스키마 검증
npu_engine.py (NPUEngine): 2차원/1차원 MAC 연산 함수 구현, 부동소수점 오차 감안 비교 정책 적용 (diff<10^−9일 경우 UNDECIDED 처리)
runner.py (Runner): 모드 1, 2 전체 흐름 제어 및 time.perf_counter() 기반 I/O 분리 시간 측정

단일 MAC 연산: N×N 크기의 정방행렬에서 N 제곱 번의 곱셈 및 가산이 이루어지므로 시간 복잡도는 O(N제곱)
모드 2 전체 테스트 (K개 패턴): 각 패턴당 Cross 필터, X 필터 2회 연산 수행, 전체 시간 복잡도: O(K×N^2)

# 4. 결과 리포트 (실패 및 성공 분석)
PASS: 3개 (size_5_2, size_13_1, size_25_2)
FAIL: 3개 (size_5_1, size_13_2, size_25_1)
3건의 FAIL 사례는 알고리즘 파싱/로직 오류가 아닌, NPU 엔진의 엄격한 부동소수점 오차 억제 정책(Epsilon=10 
−9 )과 데이터의 연산 수치 특성에 의해 발생

1. 데이터 라벨화 (+/cross->cross,X/x->X ), 비교하기 전에 expected 값이 저장된거임
2. Cross 점수가 높으면 → "Cross"
X 점수가 높으면 → "X"
두 점수가 거의 같으면 → "UNDECIDED"
3. runner.py에서 문자열 비교 (엔진 예측값==변환된 정답 이면 pass, 아니면 fail)

json 데이터를 보면 필터는 5_1,13_2,25_1 의 중앙값이 0.9 7.5 4.9 로 주변의 1.0 0.3 1.0 과 큰 차이를 가짐.
4. 1. size_5_1은 
Cross 점수: 0.9
X 점수: 0.8999999999999999
10^-9 허용 오차 안이므로 값이 같다고 판정되어 prediction: "UNDECIDED"
runner.py에서 
prediction = "UNDECIDED"
expected_label = "X"
를 비교하면 다른 문자이므로 fail을 준다. 

4. 2. size_5_2 은
Cross 점수: 8.9
X 점수: 0.1
점수 차이가 오차 범위를 훨씬 뛰어넘고, Cross 점수가 압도적으로 높아서 prediction: "Cross"
runner.py에서 
prediction = "Cross"
expected_label = "Cross"
를 비교하면 같은 문자이므로 pass을 준다. 

4. 3. size_13_1은
Cross 점수: 0.3
X 점수: 14.700000000000008
점수 차이가 약 14.4로 오차 범위를 훨씬 뛰어넘고, X 점수가 압도적으로 높아서 prediction: "X"
runner.py에서
prediction = "X"
expected_label = "X"
를 비교하면 같은 문자이므로 PASS를 준다.

4. 4. size_13_2는
Cross 점수: 7.499999999999997
X 점수: 7.5
두 점수의 차이가 허용 오차 안이므로 값이 같다고 판정되어 prediction: "UNDECIDED"
runner.py에서
prediction = "UNDECIDED"
expected_label = "Cross"
를 비교하면 다른 문자이므로 FAIL을 준다.

4. 5. size_25_1은
Cross 점수: 4.9
X 점수: 4.899999999999999
두 점수의 차이가 허용 오차 안이므로 값이 같다고 판정되어 prediction: "UNDECIDED"
runner.py에서
prediction = "UNDECIDED"
expected_label = "X"
를 비교하면 다른 문자이므로 FAIL을 준다.

4. 6. size_25_2는
Cross 점수: 52.9
X 점수: 0.1
점수 차이가 약 52.8로 오차 범위를 훨씬 뛰어넘고, Cross 점수가 압도적으로 높아서 prediction: "Cross"
runner.py에서
prediction = "Cross"
expected_label = "Cross"
를 비교하면 같은 문자이므로 PASS를 준다.



# 5. 요구사항에 따라 파일 구조 짜기

n*n 필터를 저장하는 클래스 파일
n*n 패턴 예외처리(행 수/열 수 불일치, 숫자 파싱 실패 시 안내 문구를 출력하고 재입력을 유도해야 한다.)
json 파일을 읽고 n을 추출, 필터와 패턴 크기 일치하는 지,라벨화
mac 연산하고 점수 비교 정책

# 6. 기술적 의사결정 및 핵심 인사이트
6. 1. time.perf_counter()를 사용 
time.time()은 시스템 시계(벽시계 시간)를 기준으로 해서 중간에 시스템 시간이 동기화되거나 수정되면 시간이 거꾸로 가거나 오차가 생길 수 있다. 
time.perf_counter()는 CPU의 고정밀 하드웨어 타이머를 직접 참조하므로, MS(밀리초) 이하의 아주 짧은 MAC 연산 시간을 오차 없이 정확하게 측정할 수 있기 때문이다. 

6. 2. 파일 로딩이나 print 시간을 빼고 연산 시간만 측정
JSON 파일을 읽어오거나 콘솔 화면에 문자를 출력하는 I/O 작업은 CPU MAC 연산보다 수천 배 이상 느린 작업이다. 순수한 NPU 연산 알고리즘의 시간 복잡도(O(N^2))와 성능을 올바르게 평가하려면 화면 출력 및 파일 로딩 시간을 제외하고 순수 이중 for 루프(MAC 연산) 구간만 perf_counter()로 감싸서 측정해야 하기 때문이다.

6. 3. UNDECIDED라는 상태를 따로 만들어 실패(FAIL)로 처리
컴퓨터의 64비트 부동소수점(IEEE 754) 연산 특성상 0.9와 0.8999999999999999처럼 미세한 이진수 누적 오차가 발생한다. 만약 단순 > 비교를 사용하면 컴퓨터의 미세 오차 때문에 잘못된 필터가 우세하다고 오판할 수 있다. 