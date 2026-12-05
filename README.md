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

- **팀원**: 20221253 양선형 · 20221007 강진우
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
