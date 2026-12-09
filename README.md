# 다층 시편 열변형 관찰 장비

양선형 · 강진우

반도체 패키징의 가열 중 휨을 관찰하는 교육용 장비 설계와 시뮬레이터입니다. 기준 시편은 Si와 Cu를 각각 0.3 mm씩 적층한 30 × 30 mm 시편입니다. 상부 카메라 C의 섀도 모아레 4위상 영상으로 전체 휨을 복원하고, 직교하는 측면 카메라 A·B로 가장자리 높이 편차를 비교합니다.

## 시뮬레이터 실행

[GitHub Pages에서 실행](https://ulsan-whale.github.io/warpage-observation-rig/) · [발표 QR 주소](https://warpage-education-lab.browncrown64.chatgpt.site/) · [단독 실행 HTML](index.html)

리플로 공정에서 목표 245 °C, 운전 30분으로 설정합니다. 기본 P 제어에서는 종료 시편 온도가 236.8 °C이고, 실험 조건에서 **CH3 적분(I) 보상**을 켜면 244.7 °C입니다. 결과 화면에서는 위상 Step 0–3과 복원 높이 지도를 선택할 수 있습니다. 이 온도들은 모의 결과이며, 보드 구동과 실물 가열 시험 및 제안 치수를 적용한 Fusion 재해석은 미실시 상태입니다.

## 저장소 구조

| 경로 | 내용 |
| --- | --- |
| [index.html](index.html) | GitHub Pages 루트의 V4 확장판 |
| [education/index.html](education/index.html) | 기존 교육 실습 링크용 동일 HTML |
| [cad-fem/RevC_DFM.pdf](cad-fem/RevC_DFM.pdf) | 가공·조립·배선·외함 도면 7쪽 |
| [docs/final/](docs/final/) | 최종보고서, 발표 순서와 슬라이드 노트, GitHub 협업보고서 |
| [firmware/](firmware/) | Arduino Uno 제어 코드와 C++ 호스트 시험 |
| [shadow-moire/shadow-moire/](shadow-moire/shadow-moire/) | 별도 섀도 모아레 웹앱과 테스트 |
| [.github/workflows/warpage-controller.yml](.github/workflows/warpage-controller.yml) | Uno 컴파일과 호스트 시험 워크플로 |

## 최종 제출 및 재현 자료

| 자료 | 링크 |
| --- | --- |
| 설계·발표 문서 | [최종보고서 공개본](docs/final/final-report.md) · [발표 순서와 슬라이드 노트](docs/final/final-presentation.md) · [GitHub 협업보고서 공개본](docs/final/github-collaboration.md) |
| 음성 설명 영상 | [시뮬레이터 시연 MP4 · 2분 10초](media/음성설명_시뮬레이션_영상.mp4) |
| 설계 자료 | [가공·상세도 7쪽](cad-fem/RevC_DFM.pdf) |
| 제어 코드 | [펌웨어와 호스트 시험](firmware) · [Uno 컴파일 및 호스트 시험 통과 로그](https://github.com/Ulsan-Whale/warpage-observation-rig/actions/runs/48252693452) |
| 변경 이력 | [최종 제출 PR #19](https://github.com/Ulsan-Whale/warpage-observation-rig/pull/19) |

## 트러블슈팅

| 단계 / 영역 | 발생 문제 / 리스크 | 원인 분석 | 조치 및 해결 방안 | 상태 |
| :--- | :--- | :--- | :--- | :--- |
| `Rev.B` · 열·구조 해석 | 점 구속(`3-2-1`)과 실제 받침 거동 불일치 및 고정 구속 시 휨 왜곡 | 선·면 강제 고정 시 Y방향 곡률이 억제되어 휨이 최대 `-94.21%` 왜곡됨 | 단순 지지(접착·클램프 금지) 원칙 확정 및 최소제곱 기준 평면 제거로 순수 휨 $W = 0.96114\text{ mm}$ 검증 | 완료 |
| `Rev.B` · 열-구조 연성 | 실제 평행 지지대 위 열적 들뜸(`Lift-off`)으로 시편 온도 강하 | 끝단 들뜸(`+0.479 mm`)으로 접촉 면적이 축소되며 공기층 접촉 열저항 증가(`-9.4% ~ -20.33%` 휨 감소) | 시편 센서(`CH3`) 외부 피드백 루프 보상 도입 및 블록 설정 상한 상향 검토 | 완료 |
| `Rev.B` · 계측·기구 | 2점 접촉 흔들림(`Rocking`) 및 측면 카메라 `B` 원시 기울기 오차 | 열전대 수직 접촉력(`5 mN`) 작용 시 `0.321 mm` 기울기 유발; 카메라 `B` 원시 영상 기울기(`0.345 mm`) 존재 | 선경 $\le 0.1\text{ mm}$ 초극세 열전대(`< 1 mN`) 적용 및 양 끝 기준선 보정 절차 의무화 | 완료 |
| `Rev.B` · 광학·간섭 | 상부 `C` 작동거리(`WD 100`) 및 블록 고정홀·격자 하강 간섭 위험 | `WD 100` 적용 시 렌즈 전면이 외함 상면 안쪽으로 침범; 시편 모서리 상승 시 격자 충돌 우려 | `WD 140` 및 $45^\circ$ 경사 입사창 반영, `C'bore` 볼트 매립, 격자 운전 하강 제한($\le 0.45\text{ mm}$, 최소 간극 $1.5\text{ mm}$) | 완료 |
| `Rev.C` · 고온 내열 확장 | 시편 평균 $150^\circ\text{C}$ 보상 및 최대 $300^\circ\text{C}$ 시나리오 시 단열판 내열 한계 | 블록 온도가 `PEEK` 유리전이온도($T_g \approx 143^\circ\text{C}$)를 초과해 장기 가열 시 체결부 눌림 우려 | 세라믹 단열판·고온 히터·센서·광학창 내열 보강 시나리오(`Rev.C`) 정의 및 독립 과온 차단(`175°C`/`320°C`) 반영 | 설계 반영 (실물 후속 검증) |
| `후속` · 3D FEM · 실측 교정 | 2D 수치 모델 기반 들뜸 검증 및 합성 영상·가상 시연 단계의 한계 | 3D 비선형 마찰 접촉 FEM 및 실물 제작 후 기준 단차 교정 미실시 | 3D 접촉 FEM 교차 검증, 기준 평판·단차 시편(`0.1/0.5/1.0 mm`) 기반 실측 교정 및 `Rev.C` 내열 하드웨어 실물 검증 | 예정 |
| Rev.D · 4위상 복원 | 위상 영상으로 높이 분포와 간극을 확인할 수 있어야 함 | 영상 밝기, 위상 펼침, 기준면 보정이 필요 | 영상 4장으로 높이 지도 복원 및 격자 간극 경고 표시 | 시뮬레이터 반영 |
| V4 · 리플로 온도 편차 | 30분 종료 온도가 목표보다 8.2 °C 낮음 | P 제어에서 정상상태 오차가 남음 | 선택형 CH3 적분 보상으로 편차를 0.3 °C로 감소 | 모의 결과 및 Uno 빌드 확인 |

### 관련 Issue

- [#1 실제 평행 지지대의 들뜸과 접촉 열저항 분석](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/1)
- [#4 Rev.B · 지지대 구속 효과와 접촉 열저항 효과가 섞임](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/4)
- [#5 Rev.C · MACOR 전면 판으로 교체하면 하부 전도가 오히려 증가](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/5)
- [#6 Rev.C · 금속 체결 볼트가 단열층을 우회하는 열교](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/6)
- [#7 Rev.C · 시편 평균 300 °C에 필요한 블록 온도가 웹 차단값보다 높음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/7)
- [#8 Rev.C · 관측창 반사·열 흔들림, 주 제어 이상 시 가열 지속 위험](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/8)
- [#9 v1 · 빈 차트·평면처럼 보이는 3D 메시, 배포 후 구버전 화면](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/9)
- [#10 v1 · 합성 휨이 2배로 출력(0.96114 → 1.92197 mm)](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/10)
- [#11 v1 · 고온 모드 목표 200 °C에서 조기 차단](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/11)
- [#12 v1 · CSV 휨 값이 모든 시점에서 같음, 측면 높이차에 기울기 포함](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/12)
- [#13 v2 · 블록 상한만 바꿔도 고온 시편 목표 편차가 지속](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/13)
- [#14 V4 · 공정 변경 후 시편 선택지가 비어 있음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/14)
- [#15 V4 · 실험 시작 직후 결과로 넘어가 3D 재생이 보이지 않음 / 차단 뒤 결과가 평평해 보임](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/15)
- [#16 V4 · 이상 신호를 운전 중 직접 입력하기 어려움 / 단면 표시 위치 오류](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/16)
- [#17 확장판 · 높이 지도 모드에서 5번 명암비 패널이 검게 표시](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/17)
- [#18 확장판 · 리플로 245 °C에서 시편이 목표보다 8.2 °C 낮음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/18)
