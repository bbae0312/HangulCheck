# HangulCheck 첫 실습

**오늘의 목표는 총점이 같아도 이전 버전보다 나빠진 문장을 찾아내는 것이다.**

## 1. 데모부터 실행하기

압축을 풀고 터미널에서 `demo.py`가 있는 폴더로 이동한다. Python 3.10 이상이면 별도 패키지, 계정, API 키가 필요 없다. 아래 명령은 macOS 기준이다.

```bash
python3 demo.py
open out/demo/report.html
python3 -m unittest discover -s tests -v
```

다른 운영체제에서는 생성된 HTML 파일을 브라우저로 연다. 매번 `demo.py`를 실행하면 `out/demo`에 두 CSV와 JSON, HTML 보고서를 다시 쓴다. 이 데모는 독립적으로 만든 24개 예문과 작은 학습용 규칙을 쓴다. 실제 NeMo 또는 LLM의 성능을 나타내지 않는다.

## 2. 정답률이 같을 때 놓치는 문제

기준과 변경 버전은 모두 21/24를 맞힌다. 새 오류와 개선의 개수가 같아서 점수에서 상쇄된다. 보고서의 ‘새 오류’와 ‘개선’을 번갈아 눌러 본다.

| ID | 입력 일부 | 기준 출력 | 변경 출력 | 판정 |
|---|---|---|---|---|
| T01 | 3시 3분 | 세 시 삼 분 | 삼 시 삼 분 | 새 오류 |
| T02 | 1시 5분 | 한 시 오 분 | 일 시 오 분 | 새 오류 |
| M01 | 6월 | 육월 | 유월 | 개선 |
| M02 | 10월 | 십월 | 시월 | 개선 |
| C06 | 20개 | 스물 개 | 스물 개 | 기존 오류 |

예문의 읽기와 띄어쓰기는 이 프로젝트에서 정한 정책이다. 자연스러운 변형이 여럿이면 `expected`에 `|`로 구분해 허용한다. D01에서 ‘공공칠’과 ‘영영칠’의 차이를 확인해 본다.

## 3. 오늘 직접 쓸 코드

1. `hangulcheck/core.py`의 `classify()`를 읽고 파일을 덮는다. 종이에 기준 정답 여부와 변경 버전 정답 여부를 축으로 2×2 표를 그린다. 여기에 ‘출력 누락’이 들어갈 수 없는 이유를 설명한다.
2. `demo.py`의 `read_time()`을 읽는다. T01에서는 같은 숫자 3이 두 번 나오는데 첫 번째와 두 번째 읽기가 왜 달라야 할까?
3. 먼저 `tests/test_time.py`를 만들고 아래 테스트를 쓴다. 테스트가 실패하는지 확인한다. 그다음 `read_time()`을 고친다. 정답 CSV나 비교기는 고치지 않는다.

```python
import unittest
from demo import read_time

class TimeTests(unittest.TestCase):
    def test_hour_and_minute_use_different_readings(self):
        self.assertEqual(read_time(3, 3, candidate=True), "세 시 삼 분")
```

4. 테스트와 데모를 다시 실행한다. **변경 버전이 23/24, 새 오류 0건, 개선 2건, 기존 오류 1건**이면 성공이다. C06은 다음 과제로 남겨 둔다.
5. 아래 질문에 영어로 30초 동안 답한다. “How can two versions have the same accuracy when one breaks previously passing cases?”

## 4. 출력 데이터로 비교하기

`examples/cases.csv`의 한 행은 한 문제다. 같은 ID로 두 시스템의 출력 CSV를 각각 준비한다. 정답을 생성 코드에 넣지 않는다. 독립적인 결과 파일은 `out/demo` 외부에 보관한다.

```bash
python3 -m hangulcheck examples/cases.csv out/demo/baseline.csv out/demo/candidate.csv --out out/check --demo --fail-on-regression
```

처음에는 의도적으로 종료 코드 1이 나온다. 수정 후에는 기존 오류가 남더라도 새 오류가 없으므로 0이다. 누락이나 잘못된 CSV는 2다. 실제 모델의 CSV에는 `--demo`를 빼고 실행한다.

## 5. 첫 주에 남길 결과

- 새 예문을 직접 6개 이상 추가한다. 먼저 기존 규칙이 지원하는 숫자 범위에서 시작한다. 시각·월·수량·코드의 어느 규칙에 속하는지 적는다.
- 별도의 테스트에서 순서를 섞은 CSV, 중복 ID, 비어 있는 출력, 허용 답안이 여러 개인 입력을 확인한다. `report.json` 안의 `categories`에서 유형별 결과를 확인한다.
- 예문과 별개로 분당 0~59 범위를 처리하는 구현을 만든다. ‘정각’과 ‘영 분’을 어떻게 채점할지 먼저 문서화한다.
- 첫 실제 비교는 공개된 도구와 직접 만든 자료로 진행한다. 사용한 버전과 옵션, 실제 결과 파일, 정상으로 인정한 읽기의 기준을 함께 기록한다. 회사 비공개 문장, 로그, 코드, 내부 성능 수치는 넣지 않는다.

## 목표와 현재 범위

이 단계의 결과물은 재사용 가능한 CSV 비교기, 작은 데모, 테스트, 리포트와 GitHub Actions 예시다. 워크플로는 테스트와 데모 요약을 실행한다. 실제 모델을 비교하거나 저장소에 자동으로 댓글을 달지 않는다. NeMo와 LLM 실행, 대규모 데이터 검토, SQLite 중단 복구는 다음 단계다.
