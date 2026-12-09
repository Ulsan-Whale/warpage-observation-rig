# 다층 시편 열변형 관찰 장비 (Warpage Observation Rig)

## 1. 장비 개요 (Overview)
- **목적:** 반도체 패키징 리플로우 (Reflow) 가열 중 이종 재료 (Si/Cu) 의 열팽창계수 (CTE) 차이로 발생하는 열변형 (Thermal Warpage) 을 정량 관찰하는 교육용 장비 설계 및 디지털 트윈 (Digital Twin) 구현
- **기준 시편:** 30 × 30 × 0.6 mm (상부 Si 0.3 mm / 하부 Cu 0.3 mm)
- **핵심 평가 KPI:** 온도 균일도 ΔT ≤ 5℃, 지지대 영향 휨 변화율 ≤ 10%, 광학 확대불확도 ≤ 25 μm

## 2. 저장소 폴더 구조 (Repository Structure)
- `/docs` : 중간고사 (Rev.B) · 기말고사 (Rev.C/D) 발표 자료 및 기술 보고서
- `/cad-fem` : 3D CAD 모델, Fusion 열해석, SimScale 열변형 · 접촉 해석 데이터
- `/src` : PID 온도 제어 로직, 안전 인터록 (Interlock) 에러 핸들링, 섀도 모아레 시뮬레이션 GUI 코드
- `/media` : 해석 결과 그래프 및 음성 설명 시뮬레이션 동영상

## 3. 브랜치 운영 규칙 (Branch Strategy)
- `main` : 검증 완료된 최종 산출물 및 문서
- `hw-cad-fem` : 기구 설계 고도화 (Rev.C), 열해석 및 비선형 접촉 해석
- `sw-control-gui` : 파이썬 (Python) 제어 알고리즘 및 디지털 트윈 GUI 개발

## 4. 주요 트러블슈팅 로그 (Troubleshooting Log)
- **Issue #1:** 3-2-1 점 구속 vs 실제 SUS304 평행 지지대 들뜸 (Lift-off) 및 접촉 열저항 문제 분석

# 다층 시편의 열변형 관찰 장비 설계 (`warpage-observation-rig`)

반도체 패키징 공정에서 발생하는 열변형(**Warpage**) 현상을 교육·실습 환경에서 직관적으로 관찰하고 정량적으로 분석하기 위한 **Si/Cu 이중층 기반 CAD 설계, 열·열변형 해석 및 계측·시뮬레이션 소프트웨어 저장소**입니다.

- **팀원**: 양선형 · 강진우
- **대상 시편 기준**: $30 \times 30 \times 0.6\text{ mm}$ ($\text{Si } 0.3\text{ mm} / \text{Cu } 0.3\text{ mm}$)
- **핵심 관측 구성**: 상부 수직 카메라 `C` (4단계 위상 이동 섀도 모아레) + 직교 측면 카메라 `A` · `B` (가장자리 실루엣 편차 $\delta h$)

---

## 1. 저장소 폴더 구조

```text
warpage-observation-rig/
├── cad-fem/                              # CAD 모델, SimScale/Fusion 해석 결과 및 도면 자료
├── docs/                                 # 발표 자료, 발표 대본, 요약·보충 보고서, 웹앱 사용 설명서
│   └── shadow-moire-webapp-guide.md      # 섀도 모아레 휨 계산 웹앱 사용 안내 및 검증 메모
├── media/                                # 장비 작동 시연 영상, 가상 시연 결과 이미지 및 샘플 데이터
├── src/                                  # 제어·해석 시뮬레이션, 가시화, 안전·연계 코드 및 웹앱
│   ├── warpage_rig_gui.py                # 통합 2루프 온도·들뜸·모아레·엣지 기본 시뮬레이터
│   ├── core1_thermal_warpage_analyzer.py # [코어 1] 온도(최대 300°C)·모아레·휨 지도·엣지 분석 및 CSV 출력
│   ├── core2_equipment_moire_visualizer.py # [코어 2] 장비 단면·광학 배치 가시화 및 교육용 투명 시편 시연
│   ├── extension_safety_revd_integration.py # [확장] 안전 인터록·오류 통제 및 Rev.D/타 장비 연계 시뮬레이터
│   └── shadow-moire-webapp/              # 상부 카메라 C 영상 4장 기반 휨(W)·높이 지도·CSV 산출 웹앱
│       └── index.html
└── README.md


## 6. 중간고사 이후 트러블슈팅 및 설계·SW 보완 기록

중간고사 기초 설계(`Rev.A`) 이후 상세 설계(`Rev.B`), 고온 내열 확장(`Rev.C`), 소프트웨어·통합 웹 대시보드·저장소 통합(`Rev.D`) 단계에서 발견된 문제와 해결 내역을 정리한 공통 로그입니다.

- **통합 웹 대시보드 링크**: https://ulsan-whale.github.io/warpage-observation-rig/

| 단계 / 영역 | 발생 문제 / 리스크 | 원인 분석 | 조치 및 해결 방안 | 상태 |
| :--- | :--- | :--- | :--- | :--- |
| `Rev.B` · 열·구조 해석 | 점 구속(`3-2-1`)과 실제 받침 거동 불일치 및 고정 구속 시 휨 왜곡 | 선·면 강제 고정 시 Y방향 곡률이 억제되어 휨이 최대 `-94.21%` 왜곡됨 | 단순 지지(접착·클램프 금지) 원칙 확정 및 최소제곱 기준 평면 제거로 순수 휨 $W = 0.96114\text{ mm}$ 검증 | 완료 |
| `Rev.B` · 열-구조 연성 | 실제 평행 지지대 위 열적 들뜸(`Lift-off`)으로 시편 온도 강하 | 끝단 들뜸(`+0.479 mm`)으로 접촉 면적이 축소되며 공기층 접촉 열저항 증가(`-9.4% ~ -20.33%` 휨 감소) | 시편 센서(`CH3`) 외부 피드백 루프 보상 도입 및 블록 설정 상한 상향 검토 | 완료 |
| `Rev.B` · 계측·기구 | 2점 접촉 흔들림(`Rocking`) 및 측면 카메라 `B` 원시 기울기 오차 | 열전대 수직 접촉력(`5 mN`) 작용 시 `0.321 mm` 기울기 유발; 카메라 `B` 원시 영상 기울기(`0.345 mm`) 존재 | 선경 $\le 0.1\text{ mm}$ 초극세 열전대(`< 1 mN`) 적용 및 양 끝 기준선 보정 절차 의무화 | 완료 |
| `Rev.B` · 광학·간섭 | 상부 `C` 작동거리(`WD 100`) 및 블록 고정홀·격자 하강 간섭 위험 | `WD 100` 적용 시 렌즈 전면이 외함 상면 안쪽으로 침범; 시편 모서리 상승 시 격자 충돌 우려 | `WD 140` 및 $45^\circ$ 경사 입사창 반영, `C'bore` 볼트 매립, 격자 운전 하강 제한($\le 0.45\text{ mm}$, 최소 간극 $1.5\text{ mm}$) | 완료 |
| `Rev.C` · 고온 내열 확장 | 시편 평균 $150^\circ\text{C}$ 보상 및 최대 $300^\circ\text{C}$ 시나리오 시 단열판 내열 한계 | 블록 온도가 `PEEK` 유리전이온도($T_g \approx 143^\circ\text{C}$)를 초과해 장기 가열 시 체결부 눌림 우려 | 세라믹 단열판·고온 히터·센서·광학창 내열 보강 시나리오(`Rev.C`) 정의 및 독립 과온 차단(`175°C`/`320°C`) 반영 | 설계 반영 (실물 후속 검증) |
| `Rev.D` · 제어·시뮬레이션 SW | Google Colab 환경 한글 폰트 깨짐 및 시뮬레이션 모듈 분산 | 리눅스 기본 폰트 한글 글리프 부재 및 온도·광학·안전 코드 분리 | `NanumGothic` 자동 설치·등록 및 `core1`(최대 $300^\circ\text{C}$·`CSV`), `core2`(장비 단면·투명 시편), `extension`(인터록·`Rev.D`) 모듈화 | 완료 |
| `Rev.D` · 통합 웹 대시보드 (`index.html`) | `GitHub Pages` 배포 후 그래프·KPI 미출력 및 탭 전환 무반응 | `<script>` 내 문자열 줄바꿈 문법 오류(`Uncaught SyntaxError`) 및 파일 중간 잘림으로 초기화 스크립트 중단 | 문자열 이스케이프 정리·완전본 교체 및 `Ctrl + F5` 캐시 초기화로 4개 탭(`Core 1·2`, `Extension`, `4-Step WebApp`) 실시간 가시화 완료 | 완료 |
| `Rev.D` · 저장소 문서 통합 | 루트 `README.md` 내 중복 본문·미닫힌 코드 펜스 및 하위 폴더 경로 혼재 | 초안과 상세본 병합 중 코드 블록(` ``` `) 누락 및 `src/` 내 중복 `README.md` 잔존 | 루트 `README.md` 단일 구조 통합, `GitHub Pages` 루트(`main / (root)`) 연결 및 대시보드 링크 명시 | 완료 |
| `후속` · 3D FEM · 실측 교정 | 2D 수치 모델 기반 들뜸 검증 및 합성 영상·가상 시연 단계의 한계 | 3D 비선형 마찰 접촉 FEM 및 실물 제작 후 기준 단차 교정 미실시 | 3D 접촉 FEM 교차 검증, 기준 평판·단차 시편(`0.1/0.5/1.0 mm`) 기반 실측 교정 및 `Rev.C` 내열 하드웨어 실물 검증 | 예정 |



## 최종 제출 및 재현 자료

| 자료 | 링크 |
| --- | --- |
| V4 교육용 시뮬레이터 확장판 | [공개 시뮬레이터](https://warpage-education-lab.browncrown64.chatgpt.site/) · [단독 실행 HTML](education/index.html) |
| 설계·발표 문서 | [최종보고서 공개본](docs/final/final-report.md) · [발표 순서와 슬라이드 노트](docs/final/final-presentation.md) · [GitHub 협업보고서 공개본](docs/final/github-collaboration.md) |
| 설계 자료 | [가공·상세도 7쪽](cad-fem/RevC_DFM.pdf) |
| 제어 코드 | [펌웨어와 호스트 시험](firmware) · [Uno 컴파일 및 호스트 시험 통과 로그](https://github.com/Ulsan-Whale/warpage-observation-rig/actions/runs/48252693452) |
| 변경 이력 | [최종 제출 PR #19](https://github.com/Ulsan-Whale/warpage-observation-rig/pull/19) |

공개 확장판의 리플로 245 °C 조건에서 30분 종료 시편 온도는 P 모드 236.8 °C, PI 모드 244.7 °C입니다. 두 수치는 시뮬레이션 결과입니다. 보드 구동, 실물 가열 시험, 제안 가공 치수를 적용한 Fusion 재해석은 미실시 상태입니다.

### 트러블슈팅 Issue

- [#4 [Rev.B] 지지대 구속 효과와 접촉 열저항 효과가 섞임](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/4)
- [#5 [Rev.C] MACOR 전면 판으로 교체하면 하부 전도가 오히려 증가](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/5)
- [#6 [Rev.C] 금속 체결 볼트가 단열층을 우회하는 열교](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/6)
- [#7 [Rev.C] 시편 평균 300 °C에 필요한 블록 온도가 웹 차단값보다 높음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/7)
- [#8 [Rev.C] 관측창 반사·열 흔들림, 주 제어 이상 시 가열 지속 위험](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/8)
- [#9 [v1] 빈 차트·평면처럼 보이는 3D 메시, 배포 후 구버전 화면](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/9)
- [#10 [v1] 합성 휨이 2배로 출력(0.96114 → 1.92197 mm)](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/10)
- [#11 [v1] 고온 모드 목표 200 °C에서 조기 차단](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/11)
- [#12 [v1] CSV 휨 값이 모든 시점에서 같음, 측면 높이차에 기울기 포함](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/12)
- [#13 [v2] 블록 상한만 바꿔도 고온 시편 목표 편차가 지속](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/13)
- [#14 [V4] 공정 변경 후 시편 선택지가 비어 있음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/14)
- [#15 [V4] 실험 시작 직후 결과로 넘어가 3D 재생이 보이지 않음 / 차단 뒤 결과가 평평해 보임](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/15)
- [#16 [V4] 이상 신호를 운전 중 직접 입력하기 어려움 / 단면 표시 위치 오류](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/16)
- [#17 [확장판] 높이 지도 모드에서 5번 명암비 패널이 검게 표시](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/17)
- [#18 [확장판] 리플로 245 °C에서 시편이 목표보다 8.2 °C 낮음](https://github.com/Ulsan-Whale/warpage-observation-rig/issues/18)
