# 코랩(Google Colab) 셀에서 실행 시 아래 2줄로 한글 폰트(NanumGothic) 설치
!apt-get -qq update && apt-get -qq install -y fonts-nanum > /dev/null 2>&1

import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import ipywidgets as widgets
from IPython.display import display, clear_output

# 한글 폰트 설정
font_candidates = [
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf",
]
font_path = next((p for p in font_candidates if __import__("os").path.exists(p)), None)
if font_path:
    fm.fontManager.addfont(font_path)
    plt.rc("font", family=fm.FontProperties(fname=font_path).get_name())
else:
    plt.rc("font", family="NanumGothic")
plt.rcParams["axes.unicode_minus"] = False

# 물리·광학 기본 파라미터 (30x30 mm Si/Cu 이중층, 격자 피치 p = 0.25 mm)
SPECIMEN_SIZE_MM = 30.0
PITCH_MM = 0.25
ALPHA_CTE_SI = 2.6e-6
ALPHA_CTE_CU = 16.5e-6
T_REF_C = 25.0

# 시나리오별 내열/운용 경고 기준 정리
SCENARIO_SPECS = {
    "Rev.B 표준 (25~150°C, PEEK/SUS304)": {
        "max_spec_c": 150.0,
        "block_warn_c": 165.0,
        "note": "PEEK(Tg 143°C) 및 150°C 관찰 기준 운용 구간",
    },
    "Rev.C 고온 확장 (최대 300°C 내열 보강 시나리오)": {
        "max_spec_c": 300.0,
        "block_warn_c": 320.0,
        "note": "세라믹 단열·고온 히터·센서·광학창 내열 보강 가정(후속 검증 필요)",
    },
}

out_export = widgets.Output()
latest_df = None


def fit_and_remove_plane(X, Y, Z):
    """2차원 좌표(X, Y) 위 높이 지도(Z)에서 최소제곱 기준 평면을 제거합니다."""
    A = np.column_stack([np.ones_like(X).ravel(), X.ravel(), Y.ravel()])
    coeff, _, _, _ = np.linalg.lstsq(A, Z.ravel(), rcond=None)
    plane = (coeff[0] + coeff[1] * X + coeff[2] * Y)
    Z_corr = Z - plane
    return Z_corr, plane


def run_core1_analysis(
    scenario,
    target_temp,
    block_limit,
    ramp_rate,
    duration_min,
    ch3_comp,
    liftoff,
    phase_step,
    tc_force,
):
    global latest_df
    spec = SCENARIO_SPECS[scenario]

    # 1. 시간 축 및 2루프 온도 응답 시뮬레이션 (CH1 블록 / CH3 시편)
    n_pts = 300
    t_min = np.linspace(0.0, float(duration_min), n_pts)
    dt_step = (t_min[1] - t_min[0]) * 60.0  # 초 단위

    # 목표 시편 온도에 도달하기 위한 램프 프로파일
    ramp_profile = np.minimum(T_REF_C + ramp_rate * t_min, float(target_temp))

    # 지지대 들뜸(Lift-off)에 따른 열저항 증가 효과 반영
    if liftoff:
        # 들뜸 공기층으로 인해 블록 대비 시편 온도 강하 경향 반영
        coupling_gain = 0.90 if ch3_comp else 0.82
        block_offset = 10.0 if ch3_comp else 2.0
    else:
        coupling_gain = 0.966
        block_offset = 5.0

    t_block = np.zeros(n_pts)
    t_spec = np.zeros(n_pts)
    t_block[0] = T_REF_C
    t_spec[0] = T_REF_C

    tau_block_s = 140.0
    tau_spec_s = 75.0 if not liftoff else 115.0

    for i in range(1, n_pts):
        if ch3_comp:
            err_spec = ramp_profile[i] - t_spec[i - 1]
            cmd_block = np.clip(ramp_profile[i] + block_offset + 0.65 * err_spec, T_REF_C, float(block_limit))
        else:
            cmd_block = np.clip(ramp_profile[i] + block_offset, T_REF_C, float(block_limit))

        t_block[i] = t_block[i - 1] + (cmd_block - t_block[i - 1]) * (1.0 - np.exp(-dt_step / tau_block_s))
        eff_target_spec = T_REF_C + coupling_gain * (t_block[i] - T_REF_C)
        t_spec[i] = t_spec[i - 1] + (eff_target_spec - t_spec[i - 1]) * (1.0 - np.exp(-dt_step / tau_spec_s))

    final_block_c = float(t_block[-1])
    final_spec_c = float(t_spec[-1])

    # 2. 2D 휨 높이 지도(Z) 및 최소제곱 기준 평면 보정
    grid_1d = np.linspace(-SPECIMEN_SIZE_MM / 2.0, SPECIMEN_SIZE_MM / 2.0, 121)
    X, Y = np.meshgrid(grid_1d, grid_1d)
    r2 = X**2 + Y**2
    r_max2 = (SPECIMEN_SIZE_MM / 2.0) ** 2

    # 시편 온도 상승량 기반 휨 스케일 (접시형 오목 변형, mm 단위)
    delta_t_eff = max(0.0, final_spec_c - T_REF_C)
    cte_diff = ALPHA_CTE_CU - ALPHA_CTE_SI
    base_warpage_mm = 0.96114 * (delta_t_eff / (145.8 - T_REF_C)) * (cte_diff / (16.5e-6 - 2.6e-6))

    # 지지대 과다 구속/들뜸 상태에 따른 미세 보정
    liftoff_factor = 0.985 if liftoff else 1.000
    Z_pure_mm = liftoff_factor * base_warpage_mm * (r2 / r_max2 - 0.5)

    # 열전대 접촉력(tc_force, mN) 및 장착 정렬 오차로 인한 기울기(tilt) 추가
    tilt_x_mm_per_mm = 0.002 + 0.0006 * tc_force
    tilt_y_mm_per_mm = 0.0015 + 0.0008 * tc_force
    Z_raw_mm = Z_pure_mm + tilt_x_mm_per_mm * X + tilt_y_mm_per_mm * Y

    Z_corr_mm, _ = fit_and_remove_plane(X, Y, Z_raw_mm)
    W_total_mm = float(np.max(Z_corr_mm) - np.min(Z_corr_mm))
    fringe_order = W_total_mm / PITCH_MM

    # 3. 섀도 모아레(Shadow Moiré) 4단계 위상 이동 무늬 생성
    phase_rad = 0.5 * np.pi * int(phase_step)
    phase_map = (2.0 * np.pi / PITCH_MM) * Z_raw_mm + phase_rad
    moire_intensity = 0.5 + 0.5 * np.cos(phase_map)

    # 4. 직교 측면 카메라 A(-Y) · B(+X) 가장자리 프로파일 (μm 단위)
    mid_idx = len(grid_1d) // 2
    # 카메라 A(-Y): Y = -15 mm 가장자리 윤곽(Z_raw 기준)
    edge_A_um = Z_raw_mm[0, :] * 1000.0
    delta_h_A_um = float(np.max(edge_A_um) - np.min(edge_A_um))

    # 카메라 B(+X): X = +15 mm 가장자리 윤곽(Z_raw 기준)
    edge_B_um = Z_raw_mm[:, -1] * 1000.0
    delta_h_B_um = float(np.max(edge_B_um) - np.min(edge_B_um))

    # 통합 데이터프레임 저장 (CSV 출력용)
    latest_df = pd.DataFrame({
        "time_min": t_min,
        "block_temp_C": t_block,
        "specimen_temp_C": t_spec,
        "target_temp_C": ramp_profile,
        "warpage_W_mm": np.full(n_pts, W_total_mm),
        "moiré_fringe_order": np.full(n_pts, fringe_order),
        "edge_A_delta_h_um": np.full(n_pts, delta_h_A_um),
        "edge_B_delta_h_um": np.full(n_pts, delta_h_B_um),
    })

    # 5. 2x2 시각화 출력
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.2))
    fig.patch.set_facecolor("white")

    # (1) 2루프 온도 응답
    ax1 = axes[0, 0]
    ax1.plot(t_min, ramp_profile, "--", color="#334155", linewidth=1.5, label="목표 시편 온도")
    ax1.plot(t_min, t_block, color="#C83E37", linewidth=2.0, label="가열 블록 (CH1)")
    ax1.plot(t_min, t_spec, color="#2B6CB0", linewidth=2.0, label="시편 온도 (CH3)")
    ax1.set_title("1. 2루프 온도 제어 응답 (최대 300°C 시나리오 지원)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("시간 (min)")
    ax1.set_ylabel("온도 (°C)")
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend(loc="lower right", fontsize=9)

    # (2) 섀도 모아레 무늬
    ax2 = axes[0, 1]
    im2 = ax2.imshow(
        moire_intensity,
        extent=[-15, 15, -15, 15],
        origin="lower",
        cmap="gray",
        vmin=0.0,
        vmax=1.0,
    )
    ax2.axvline(-12.0, color="#38BDF8", linestyle="--", linewidth=1.2, label="지지대 중심(X=±12 mm)")
    ax2.axvline(12.0, color="#38BDF8", linestyle="--", linewidth=1.2)
    ax2.set_title(f"2. 섀도 모아레 무늬 (Step {phase_step}, ~{fringe_order:.2f}차수)", fontsize=11, fontweight="bold")
    ax2.set_xlabel("X (mm)")
    ax2.set_ylabel("Y (mm)")
    ax2.legend(loc="upper right", fontsize=8.5)
    plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04, label="정규화 휘도")

    # (3) 보정 후 휨 높이 지도 (μm)
    ax3 = axes[1, 0]
    cf3 = ax3.contourf(X, Y, Z_corr_mm * 1000.0, levels=20, cmap="viridis")
    ax3.set_title(f"3. 평면 보정 후 휨 높이 지도 (W = {W_total_mm:.4f} mm)", fontsize=11, fontweight="bold")
    ax3.set_xlabel("X (mm)")
    ax3.set_ylabel("Y (mm)")
    ax3.set_aspect("equal")
    plt.colorbar(cf3, ax=ax3, fraction=0.046, pad=0.04, label="보정 높이 (μm)")

    # (4) 측면 카메라 A·B 가장자리 프로파일 (μm)
    ax4 = axes[1, 1]
    ax4.plot(grid_1d, edge_A_um, color="#1E293B", linewidth=2.0, label=f"카메라 A (-Y 가장자리, Δh={delta_h_A_um:.1f} μm)")
    ax4.plot(grid_1d, edge_B_um, "--", color="#D97706", linewidth=2.0, label=f"카메라 B (+X 가장자리, Δh={delta_h_B_um:.1f} μm)")
    ax4.set_title("4. 측면 카메라 A·B 가장자리 프로파일", fontsize=11, fontweight="bold")
    ax4.set_xlabel("좌표 (mm)")
    ax4.set_ylabel("높이 Z (μm)")
    ax4.grid(True, linestyle=":", alpha=0.6)
    ax4.legend(loc="best", fontsize=8.5)

    plt.tight_layout()
    plt.show()

    # 시나리오 경고 메시지 출력
    warnings_list = []
    if final_block_c > spec["block_warn_c"]:
        warnings_list.append(f"블록 온도({final_block_c:.1f}°C)가 시나리오 권장 상한({spec['block_warn_c']:.0f}°C)을 초과했습니다.")
    if not ch3_comp and liftoff:
        warnings_list.append("들뜸 상태에서 CH3 피드백 보상이 꺼져 있어 시편 온도 강하 오차가 커질 수 있습니다.")

    print(
        f"[통합 요약] 시나리오: {scenario} | 최종 블록: {final_block_c:.2f} °C | "
        f"최종 시편: {final_spec_c:.2f} °C | 순수 휨 W: {W_total_mm:.4f} mm ({W_total_mm*1000:.1f} μm)"
    )
    print(f"[참고] {spec['note']}")
    for w in warnings_list:
        print(f"[주의] {w}")


def on_export_csv(_):
    with out_export:
        clear_output(wait=True)
        if latest_df is None:
            print("먼저 분석을 실행해 주세요.")
            return
        buf = io.StringIO()
        latest_df.to_csv(buf, index=False)
        csv_text = buf.getvalue()
        print(f"CSV 데이터 준비 완료 ({len(latest_df)}행). 아래 내용 일부를 미리 확인합니다:")
        print("\n".join(csv_text.splitlines()[:6]))
        # 코랩에서 파일로 저장하려면 아래 주석 해제:
        # latest_df.to_csv("core1_thermal_warpage_summary.csv", index=False)


# 위젯 구성
w_scenario = widgets.Dropdown(
    options=list(SCENARIO_SPECS.keys()),
    value="Rev.B 표준 (25~150°C, PEEK/SUS304)",
    description="운용 시나리오",
)
w_target_temp = widgets.FloatSlider(
    value=150.0, min=30.0, max=300.0, step=5.0, description="목표온도(°C)"
)
w_block_limit = widgets.FloatSlider(
    value=175.0, min=150.0, max=330.0, step=5.0, description="블록상한(°C)"
)
w_ramp_rate = widgets.FloatSlider(
    value=5.0, min=1.0, max=25.0, step=1.0, description="승온속도(°C/m)"
)
w_duration = widgets.IntSlider(
    value=15, min=2, max=90, step=1, description="해석시간(분)"
)
w_ch3_comp = widgets.Checkbox(
    value=True, description="CH3 피드백 보상"
)
w_liftoff = widgets.Checkbox(
    value=True, description="지지대 들뜸 반영"
)
w_phase_step = widgets.Dropdown(
    options=[("0 (0°)", 0), ("1 (90°)", 1), ("2 (180°)", 2), ("3 (270°)", 3)],
    value=0,
    description="위상스텝",
)
w_tc_force = widgets.FloatSlider(
    value=0.0, min=0.0, max=15.0, step=0.5, description="열전대힘(mN)"
)
btn_csv = widgets.Button(description="통합 데이터 CSV 미리보기", button_style="info")
btn_csv.on_click(on_export_csv)

ui = widgets.interactive(
    run_core1_analysis,
    scenario=w_scenario,
    target_temp=w_target_temp,
    block_limit=w_block_limit,
    ramp_rate=w_ramp_rate,
    duration_min=w_duration,
    ch3_comp=w_ch3_comp,
    liftoff=w_liftoff,
    phase_step=w_phase_step,
    tc_force=w_tc_force,
)

display(ui)
display(btn_csv, out_export)
