# 코랩(Google Colab) 셀에서 실행 시 한글 폰트(NanumGothic) 설치
!apt-get -qq update && apt-get -qq install -y fonts-nanum > /dev/null 2>&1

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import ipywidgets as widgets
from IPython.display import display

# 한글 폰트 설정
font_candidates = [
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
]
font_path = next((p for p in font_candidates if os.path.exists(p)), None)
if font_path:
    fm.fontManager.addfont(font_path)
    plt.rc("font", family=fm.FontProperties(fname=font_path).get_name())
else:
    plt.rc("font", family="NanumGothic")
plt.rcParams["axes.unicode_minus"] = False

# 타 패키징 장비 및 공정 연계 시나리오 정의 (Rev.D 확장 개념 모델)
TARGET_EQUIPMENT_SCENARIOS = {
    "본 관찰 장비 (Si/Cu 워피지 리그, ~150°C/300°C)": {
        "max_temp_c": 150.0,
        "ext_temp_c": 300.0,
        "role": "다층 시편 휨(W) 및 가장자리(δh) 교육·계측 기준 장비",
        "link_note": "상부 섀도 모아레 + 직교 측면 카메라 A·B로 기준 휨 프로파일 산출",
    },
    "리플로우 오븐 프로파일 연계 (피크 ~245°C 가정)": {
        "max_temp_c": 245.0,
        "ext_temp_c": 260.0,
        "role": "솔더 페이스트 용융·응고 구간 열이력 연계 평가",
        "link_note": "실제 리플로우 피크 구간은 내열 단열·히터·안전 재설계 및 고온 계측 교정 필요",
    },
    "열압착 본딩(TCB) 공정 연계 (가열·하중·정합 맥락)": {
        "max_temp_c": 300.0,
        "ext_temp_c": 350.0,
        "role": "다이-기판 접합 전후 열팽창 미스매치 및 휨 간섭 검토",
        "link_note": "본 관찰 장비는 무하중 휨 관찰 목적이며, TCB 본딩 하중/정합 공정과 분리 해석",
    },
    "상용 섀도 모아레 시스템 연계 (TherMoiré AXP 2.0 비교)": {
        "max_temp_c": 250.0,
        "ext_temp_c": 300.0,
        "role": "전면 표면 높이 맵(Height Map) 데이터 포맷·기울기 보정 기준 정합",
        "link_note": "최소제곱 기준 평면 제거 후 휨(W) 산출 규칙 및 4단계 위상 이동 검증 연계",
    },
}


def evaluate_safety_and_error_control(
    block_temp_c,
    access_temp_c,
    grating_gap_mm,
    tc_force_mn,
    e_stop_active,
    door_open,
    sensor_fault,
    ch3_comp,
    liftoff,
    rev_mode,
    target_equip,
    wd_c_mm,
    grating_pitch_mm,
):
    # 1. 버전별 안전·운용 기준 설정
    if "Rev.C" in rev_mode:
        overtemp_trip_c = 320.0
        design_max_c = 300.0
    elif "Rev.D" in rev_mode:
        overtemp_trip_c = 175.0 if not liftoff else 195.0
        design_max_c = 150.0
    else:  # Rev.B 기준
        overtemp_trip_c = 175.0
        design_max_c = 150.0

    min_safe_gap_mm = 1.5
    safe_access_unlock_c = 45.0
    safe_tc_force_mn = 1.0

    # 2. 안전 인터록 및 오류 통제 상태 판정
    trips = []
    mitigations = []

    if e_stop_active:
        trips.append("비상정지(E-Stop) 작동 → 히터 전원 물리 차단")
    if door_open and block_temp_c > safe_access_unlock_c:
        trips.append("고온 상태 전면 도어 개방 감지 → 인터록 차단 및 경보")
    if block_temp_c > overtemp_trip_c:
        trips.append(f"블록 온도({block_temp_c:.1f}°C)가 독립 과온 한계({overtemp_trip_c:.0f}°C) 초과 → 접촉기 차단")
    if sensor_fault:
        trips.append("온도 센서 단선/이상 감지 → 가열 금지 및 안전 측 잠금 유지")

    heater_enabled = len(trips) == 0
    door_locked = (block_temp_c > safe_access_unlock_c) or (access_temp_c > safe_access_unlock_c) or sensor_fault or e_stop_active

    # 오류 통제 로직 진단
    if liftoff and not ch3_comp:
        mitigations.append("오류 통제 필요: 들뜸 공기층 열저항으로 시편 온도 강하 위험 → CH3 외부 피드백 루프 활성화 권장")
    elif liftoff and ch3_comp:
        mitigations.append("오류 통제 적용 중: CH3 시편 피드백 보상으로 들뜸 열저항에 따른 온도 강하 오차 억제")

    if tc_force_mn > safe_tc_force_mn:
        mitigations.append(f"오류 통제 필요: 열전대 접촉력({tc_force_mn:.1f} mN) 과다 → 2점 접촉 흔들림(틸트) 발생, 초극세 열전대(<1 mN) 및 기준선 보정 적용")
    else:
        mitigations.append("오류 통제 양호: 열전대 접촉력이 저하중 기준(≤1 mN) 이내이며 기준선 보정과 병행")

    if grating_gap_mm < min_safe_gap_mm:
        mitigations.append(f"오류 통제 필요: 격자-시편 간극({grating_gap_mm:.2f} mm)이 최소 안전 간극({min_safe_gap_mm:.1f} mm) 미만 → 격자 상승(Z+) 및 하강 한계 제한 필요")
    else:
        mitigations.append(f"오류 통제 양호: 격자-시편 간극({grating_gap_mm:.2f} mm)이 최소 안전 간극({min_safe_gap_mm:.1f} mm) 이상 확보")

    if block_temp_c > design_max_c + 15.0 and "Rev.C" not in rev_mode:
        mitigations.append(f"설계 범위 주의: 현재 모드의 기준 온도({design_max_c:.0f}°C)를 크게 초과 → 내열 소재/상한 재검토 필요")

    # 3. 시간 경과에 따른 안전 냉각 & 도어 잠금 해제 시퀀스 시뮬레이션
    t_sec = np.linspace(0, 1200, 241)  # 0 ~ 20분(1200초)
    tau_cool = 320.0 if heater_enabled else 260.0
    t_ambient = 25.0

    if heater_enabled:
        # 히터 활성 시 목표 블록 온도 근접 추종
        t_block_seq = t_ambient + (block_temp_c - t_ambient) * (1.0 - np.exp(-t_sec / 180.0))
        t_acc_seq = t_ambient + (access_temp_c - t_ambient) * (1.0 - np.exp(-t_sec / 240.0))
    else:
        # 차단/냉각 시 감쇠 곡선
        t_block_seq = t_ambient + (block_temp_c - t_ambient) * np.exp(-t_sec / tau_cool)
        t_acc_seq = t_ambient + (access_temp_c - t_ambient) * np.exp(-t_sec / (tau_cool * 1.1))

    # 4. Rev.D 조립 파라미터 및 타 장비 연계 지표 계산
    # 예상 2점 접촉 기울기(mm) 및 모아레 1차수 높이 감도(mm/fringe)
    est_tilt_mm = 0.064 * tc_force_mn if liftoff else 0.015 * tc_force_mn
    fringe_sensitivity_mm = grating_pitch_mm  # α=45°, β=0° 기준 1차수 = p
    equip_info = TARGET_EQUIPMENT_SCENARIOS[target_equip]

    # 5. 시각화 구성 (2x2)
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.0))
    fig.patch.set_facecolor("white")

    # (1) 냉각/온도 추이 및 45°C 도어 잠금 해제 기준선
    ax1 = axes[0, 0]
    ax1.plot(t_sec / 60.0, t_block_seq, color="#DC2626", linewidth=2.0, label="가열 블록(CH1) 추이")
    ax1.plot(t_sec / 60.0, t_acc_seq, color="#2563EB", linewidth=2.0, label="접근면(CH4/CH5) 추이")
    ax1.axhline(safe_access_unlock_c, color="#059669", linestyle="--", linewidth=1.4, label="도어 해제 기준 (45°C)")
    ax1.axhline(overtemp_trip_c, color="#7C2D12", linestyle=":", linewidth=1.3, label=f"과온 차단 기준 ({overtemp_trip_c:.0f}°C)")
    ax1.set_title("1. 안전 인터록 및 냉각·잠금 해제 시퀀스", fontsize=11, fontweight="bold")
    ax1.set_xlabel("경과 시간 (분)")
    ax1.set_ylabel("온도 (°C)")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="best", fontsize=8.3)

    # (2) 오류 요인별 통제 상태 막대 비교
    ax2 = axes[0, 1]
    err_labels = ["열전대 접촉 틸트\n(기준 ≤0.064 mm)", "격자 간극 여유\n(최소 1.50 mm)", "상부 WD 여유\n(Rev.B 기준 140 mm)"]
    err_vals = [est_tilt_mm, grating_gap_mm, wd_c_mm]
    ref_vals = [0.064, min_safe_gap_mm, 140.0]
    x_idx = np.arange(len(err_labels))
    width = 0.35
    ax2.bar(x_idx - width / 2, err_vals, width, color="#3B82F6", label="현재 설정값")
    ax2.bar(x_idx + width / 2, ref_vals, width, color="#94A3B8", label="기준/권장값")
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(err_labels, fontsize=8.5)
    ax2.set_ylabel("값 (mm)")
    ax2.set_title("2. Rev.D 조립 파라미터 & 오류 통제 지표", fontsize=11, fontweight="bold")
    ax2.grid(True, axis="y", linestyle=":", alpha=0.6)
    ax2.legend(loc="upper left", fontsize=8.5)

    # (3) 타 패키징 장비 연계 온도 범위 비교
    ax3 = axes[1, 0]
    eq_names = [k.split("(")[0].strip() for k in TARGET_EQUIPMENT_SCENARIOS.keys()]
    eq_std = [v["max_temp_c"] for v in TARGET_EQUIPMENT_SCENARIOS.values()]
    eq_ext = [v["ext_temp_c"] for v in TARGET_EQUIPMENT_SCENARIOS.values()]
    y_idx = np.arange(len(eq_names))
    ax3.barh(y_idx - 0.18, eq_std, height=0.34, color="#0F766E", label="기준 운용 온도 (°C)")
    ax3.barh(y_idx + 0.18, eq_ext, height=0.34, color="#F59E0B", label="확장/고온 검토 온도 (°C)")
    ax3.set_yticks(y_idx)
    ax3.set_yticklabels(eq_names, fontsize=8.3)
    ax3.set_xlabel("온도 (°C)")
    ax3.set_title("3. 타 패키징 장비·공정 연계 온도 스펙트럼", fontsize=11, fontweight="bold")
    ax3.grid(True, axis="x", linestyle=":", alpha=0.6)
    ax3.legend(loc="lower right", fontsize=8.3)

    # (4) 시스템 상태 요약 카드형 시각화
    ax4 = axes[1, 1]
    ax4.axis("off")
    status_bg = "#ECFDF5" if (heater_enabled and len(mitigations) == 3 and "필요" not in "".join(mitigations)) else "#FEF2F2"
    ax4.add_patch(plt.Rectangle((0.02, 0.04), 0.96, 0.92, facecolor=status_bg, edgecolor="#64748B", linewidth=1.2))
    summary_lines = [
        f"모드: {rev_mode}",
        f"히터 전원 허용: {'YES (정상)' if heater_enabled else 'NO (차단됨)'}",
        f"도어 잠금 상태: {'LOCKED (고온/이상)' if door_locked else 'UNLOCKED (안전)'}",
        f"모아레 1차수 감도: {fringe_sensitivity_mm:.3f} mm / fringe",
        f"예상 접촉 틸트: {est_tilt_mm:.3f} mm",
        f"연계 대상: {target_equip}",
        f"연계 역할: {equip_info['role']}",
    ]
    y_pos = 0.86
    for idx_l, line_txt in enumerate(summary_lines):
        ax4.text(
            0.06,
            y_pos,
            line_txt,
            fontsize=9.2 if idx_l > 0 else 10.2,
            fontweight="bold" if idx_l in [0, 1, 2] else "normal",
            color="#0F172A",
            transform=ax4.transAxes,
        )
        y_pos -= 0.125
    ax4.set_title("4. 안전·Rev.D·타 장비 연계 상태 요약", fontsize=11, fontweight="bold")

    plt.tight_layout()
    plt.show()

    # 텍스트 로그 출력
    print("=== [확장 1: 안전장비 & 오류 통제 진단] ===")
    if trips:
        for t in trips:
            print(f"  [차단/인터록] {t}")
    else:
        print("  [차단/인터록] 활성 차단 조건 없음 (정상 운전 가능)")
    for m in mitigations:
        print(f"  · {m}")

    print("\n=== [확장 2: Rev.D 조립 설정 & 타 패키징 장비 연계] ===")
    print(f"  · Rev.D 조립 설정: 상부 C WD={wd_c_mm:.1f} mm, 격자 피치 p={grating_pitch_mm:.3f} mm, 격자 간극={grating_gap_mm:.2f} mm")
    print(f"  · 연계 비고: {equip_info['link_note']}")


# 위젯 구성
w_rev = widgets.Dropdown(
    options=["Rev.B (150°C 기준)", "Rev.C (300°C 내열 보강)", "Rev.D (SW·조립·연계 통합)"],
    value="Rev.D (SW·조립·연계 통합)",
    description="설계 버전",
)
w_blk_t = widgets.FloatSlider(value=155.0, min=25.0, max=340.0, step=5.0, description="블록온도(°C)")
w_acc_t = widgets.FloatSlider(value=42.0, min=25.0, max=120.0, step=1.0, description="접근면온도(°C)")
w_gap_d = widgets.FloatSlider(value=3.0, min=0.5, max=5.0, step=0.1, description="격자간극(mm)")
w_tc_f = widgets.FloatSlider(value=0.5, min=0.0, max=10.0, step=0.5, description="열전대힘(mN)")
w_wd_c = widgets.FloatSlider(value=140.0, min=100.0, max=180.0, step=5.0, description="C 작동거리")
w_pitch = widgets.FloatSlider(value=0.25, min=0.10, max=0.50, step=0.05, description="격자피치(mm)")
w_estop = widgets.Checkbox(value=False, description="비상정지(E-Stop)")
w_door = widgets.Checkbox(value=False, description="도어 열림")
w_sensor_err = widgets.Checkbox(value=False, description="센서 단선 오류")
w_ch3 = widgets.Checkbox(value=True, description="CH3 보상")
w_lift = widgets.Checkbox(value=True, description="들뜸 반영")
w_equip = widgets.Dropdown(
    options=list(TARGET_EQUIPMENT_SCENARIOS.keys()),
    value="본 관찰 장비 (Si/Cu 워피지 리그, ~150°C/300°C)",
    description="연계 장비",
)

ui_ext = widgets.interactive(
    evaluate_safety_and_error_control,
    block_temp_c=w_blk_t,
    access_temp_c=w_acc_t,
    grating_gap_mm=w_gap_d,
    tc_force_mn=w_tc_f,
    e_stop_active=w_estop,
    door_open=w_door,
    sensor_fault=w_sensor_err,
    ch3_comp=w_ch3,
    liftoff=w_lift,
    rev_mode=w_rev,
    target_equip=w_equip,
    wd_c_mm=w_wd_c,
    grating_pitch_mm=w_pitch,
)

display(ui_ext)
