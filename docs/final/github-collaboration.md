> GitHub 협업보고서의 텍스트 공개본입니다. 삽입 이미지와 원본 서식은 제출본에서 확인할 수 있습니다. [가공도](../../cad-fem/RevC_DFM.pdf)

# 다층 시편의 열변형 관찰 장비

첨단 패키징 기술  |  GitHub 협업 기록
양선형 · 강진우  ·  2026.12.09.

## 1. 개발 이력과 제출 범위

강진우는 제어 GUI와 v1·v2 시뮬레이터를 개발했고, 이 작업은 PR #2로 main에 병합됐다. 양선형은 기구·열해석과 V4 교육 실습판을 담당했다. Issue #1에는 시편 들뜸과 지지 조건을 구분한 검토 근거가 남아 있다.

최종 정리에서는 개발 중 기록한 문제 15건을 사후 등록했다. 각 Issue에 문제, 원인, 변경 및 확인 근거를 정리하고 README에서 연결했다. final/education-portfolio 브랜치에 확장판 HTML, 7쪽 도면, 펌웨어, Uno 컴파일 검사 설정을 올렸다. 보고서 작성 당시 PR #19는 병합 대기 상태였다.

그림 1. 제출 브랜치(final/education-portfolio)의 커밋과 파일 경로를 Git에서 조회한 결과

PR #19  https://github.com/Ulsan-Whale/warpage-observation-rig/pull/19

제출 브랜치  https://github.com/Ulsan-Whale/warpage-observation-rig/tree/final/education-portfolio

## 2. 재현 사례 · 리플로 제어 오차 (Issue #18)

목표 245 °C, 운전 30분에서 CH3 비례 보상만 켜면 시편은 236.8 °C에 머문다. 같은 운전 조건에서 적분 보상을 켜면 244.7 °C에 도달한다. 두 수치는 교육용 브라우저 열모델의 종료값이다. C++ 호스트 시험의 장시간 PI 결과 245.09 °C는 시험 시간과 열모델이 달라 별도로 관리한다.

Issue #18  https://github.com/Ulsan-Whale/warpage-observation-rig/issues/18

## 3. Issue별 변경 이력

번호는 공개 저장소의 실제 Issue 번호다. 등록일은 개발 시점과 구분한다.

| Issue | 제목 |
| --- | --- |
| [#4](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/4) | [Rev.B] 지지대 구속 효과와 접촉 열저항 효과가 섞임 |
| [#5](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/5) | [Rev.C] MACOR 전면 판으로 교체하면 하부 전도가 오히려 증가 |
| [#6](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/6) | [Rev.C] 금속 체결 볼트가 단열층을 우회하는 열교 |
| [#7](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/7) | [Rev.C] 시편 평균 300 °C에 필요한 블록 온도가 웹 차단값보다 높음 |
| [#8](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/8) | [Rev.C] 관측창 반사·열 흔들림, 주 제어 이상 시 가열 지속 위험 |
| [#9](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/9) | [v1] 빈 차트·평면처럼 보이는 3D 메시, 배포 후 구버전 화면 |
| [#10](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/10) | [v1] 합성 휨이 2배로 출력(0.96114 → 1.92197 mm) |
| [#11](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/11) | [v1] 고온 모드 목표 200 °C에서 조기 차단 |
| [#12](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/12) | [v1] CSV 휨 값이 모든 시점에서 같음, 측면 높이차에 기울기 포함 |
| [#13](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/13) | [v2] 블록 상한만 바꿔도 고온 시편 목표 편차가 지속 |
| [#14](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/14) | [V4] 공정 변경 후 시편 선택지가 비어 있음 |
| [#15](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/15) | [V4] 실험 시작 직후 결과로 넘어가 3D 재생이 보이지 않음 / 차단 뒤 결과가 평평해 보임 |
| [#16](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/16) | [V4] 이상 신호를 운전 중 직접 입력하기 어려움 / 단면 표시 위치 오류 |
| [#17](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/17) | [확장판] 높이 지도 모드에서 5번 명암비 패널이 검게 표시 |
| [#18](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/18) | [확장판] 리플로 245 °C에서 시편이 목표보다 8.2 °C 낮음 |

## 4. 검증 범위

첫 Uno 빌드에서 제어 모드 PI와 Arduino.h의 원주율 매크로 PI가 충돌했다. 모드 이름을 변경하고 시리얼 START 명령의 실수 파싱도 AVR에 맞게 수정했다. Arduino Uno 대상 컴파일과 호스트 C++ 시험 모두 통과했다. 보드 탑재와 실물 가열 시험은 후속 검증으로 남는다.

검증 커밋 ec4e03d · GitHub Actions 실행 #2  https://github.com/Ulsan-Whale/warpage-observation-rig/actions/runs/48252693452
