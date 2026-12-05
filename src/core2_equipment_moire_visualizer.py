# 코랩(Google Colab) 셀에서 실행 시 한글 폰트(NanumGothic) 설치
!apt-get -qq update && apt-get -qq install -y fonts-nanum > /dev/null 2>&1

import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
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

# 주요 부품 설명 데이터베이스 (Rev.B 도면 기준)
COMPONENT_INFO = {
    "전체 보기": {
        "spec": "외곽 450×450 mm 기준판 · 외함 200×200×180 mm · 전체 높이 347 mm",
        "role": "상부 섀도 모아레(C)와 직교 측면 카메라(A·B)를 결합한 다층 시편 열변형 관찰 장치",
    },
    "상부 카메라 C & 45° 조명": {
        "spec": "C: 0.17× 텔레센트릭(WD 140, Z=195.6 mm) · 조명: -X/+Z 45° 백색 LED",
        "role": "격자와 시편 그림자 간섭 무늬를 수직 촬영하여 표면 전체 높이 지도 및 휨(W) 복원",
    },
    "Ronchi 격자 & Z 스테이지": {
        "spec": "피치 p=0.25 mm 석영 격자(Z=58.6 mm) · 4단계 위상 이동(0/62.5/125/187.5 μm)",
        "role": "격자 높이를 정밀 이동시켜 분수 차수까지 섀도 모아레 위상을 정량 복원",
    },
    "시편 (Si/Cu 또는 투명 시편)": {
        "spec": "30×30×0.6 mm · 계면 Z=55.3 mm · 지지대 위 단순 지지",
        "role": "열팽창 차이로 접시형 변형 발생; 투명 시편은 표면 반사 부족으로 무광 처리/기준면 필요",
    },
    "가열 블록 & PEEK/세라믹 단열": {
        "spec": "Al 6061(60×60×20 mm, 50W×2) · SUS304 받침(높이 3 mm) · 하부 단열층",
        "role": "시편에 균일한 열을 공급하고 하부 베이스로의 열손실 억제",
    },
    "직교 측면 카메라 A · B": {
        "spec": "광축 Z=55.3 mm · WD 100 mm · 0.17× 텔레센트릭(20.3 μm/px)",
        "role": "카메라 A(-Y)는 중앙 휨 윤곽, 카메라 B(+X)는 직교 방향 가장자리 휨(δh) 및 들뜸 관찰",
    },
}


def draw_core2_visualization(
    focus_part,
    specimen_type,
    grating_gap_mm,
    phase_step,
    warpage_mm,
    show_rays,
):
    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.6))
    fig.patch.set_facecolor("white")

    # ---------------------------------------------------------
    # [패널 1] 최종 장비 Y=0 중앙 단면 가시화 (CAD/도면 치수 기반)
    # ---------------------------------------------------------
    ax1 = axes[0]
    ax1.set_xlim(-165, 195)
    ax1.set_ylim(-15, 250)
    ax1.set_aspect("equal")
    ax1.set_title("1. 최종 장비 중앙 단면 가시화 (Y=0)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("X 좌표 (mm)")
    ax1.set_ylabel("높이 Z (mm)")
    ax1.grid(True, linestyle=":", alpha=0.45)

    # 광학 브레드보드 (기준판)
    ax1.add_patch(patches.Rectangle((-160, -12), 350, 12, facecolor="#334155", edgecolor="#0F172A"))
    # 외함 (200 x 180 mm, 벽 두께 11.8 mm)
    ax1.add_patch(patches.Rectangle((-100, 0), 200, 180, facecolor="#E2E8F0", edgecolor="#475569", linewidth=1.5))
    ax1.add_patch(patches.Rectangle((-88.2, 11.8), 176.4, 156.4, facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.0))

    # 상부 관측창 (Z=180~185)
    ax1.add_patch(patches.Rectangle((-40, 178), 80, 7, facecolor="#BAE6FD", edgecolor="#0284C7", alpha=0.75))

    # 베이스(Z=16~22), 단열판(Z=22~32), 가열 블록(Z=32~52)
    hl_heater = "#FDE047" if focus_part == "가열 블록 & PEEK/세라믹 단열" else "#CBD5E1"
    ax1.add_patch(patches.Rectangle((-50, 16), 100, 6, facecolor="#94A3B8", edgecolor="#334155"))
    ax1.add_patch(patches.Rectangle((-35, 22), 70, 10, facecolor="#D97706", edgecolor="#78350F", alpha=0.75))
    ax1.add_patch(patches.Rectangle((-30, 32), 60, 20, facecolor=hl_heater, edgecolor="#1E293B", linewidth=1.3))
    ax1.text(0, 41, "가열 블록\n(Al 6061)", ha="center", va="center", fontsize=7.5, fontweight="bold")

    # 평행 지지대 2개 (X=±12, 폭 2, 높이 3, Z=52~55)
    ax1.add_patch(patches.Rectangle((-13, 52), 2, 3, facecolor="#475569", edgecolor="black"))
    ax1.add_patch(patches.Rectangle((11, 52), 2, 3, facecolor="#475569", edgecolor="black"))

    # 시편 (Z=55~55.6, 휨 과장 표시)
    xs = np.linspace(-15, 15, 60)
    zs = 55.3 + (warpage_mm * 3.5) * ((xs / 15.0) ** 2 - 0.5)
    spec_color = "#38BDF8" if "투명" in specimen_type else "#1E293B"
    spec_lw = 3.2 if focus_part == "시편 (Si/Cu 또는 투명 시편)" else 2.4
    ax1.plot(xs, zs, color=spec_color, linewidth=spec_lw, label="시편(변형 과장)")

    # Ronchi 격자 (Z = 55.6 + grating_gap_mm)
    z_grating = 55.6 + grating_gap_mm
    g_color = "#EF4444" if focus_part == "Ronchi 격자 & Z 스테이지" else "#0F172A"
    ax1.plot([-25, 25], [z_grating, z_grating], color=g_color, linewidth=2.5)
    for gx in np.linspace(-22, 22, 15):
        ax1.plot([gx, gx], [z_grating - 0.8, z_grating + 0.8], color=g_color, linewidth=1.0)
    ax1.text(32, z_grating, f"격자(간극 {grating_gap_mm:.1f}mm)", va="center", fontsize=7.5, color=g_color)

    # 상부 카메라 C (렌즈 전면 Z=195.6) & 45도 조명
    c_color = "#DC2626" if focus_part == "상부 카메라 C & 45° 조명" else "#1D4ED8"
    ax1.add_patch(patches.Rectangle((-16, 195.6), 32, 42, facecolor=c_color, edgecolor="black", alpha=0.85))
    ax1.text(0, 216, "카메라 C\n(WD 140)", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")

    # 45도 조명 하우징 (-X 상단)
    light_box = patches.Polygon([[-125, 165], [-105, 185], [-85, 165], [-105, 145]], closed=True, facecolor="#F59E0B", edgecolor="black")
    ax1.add_patch(light_box)
    ax1.text(-132, 186, "45° LED 조명", fontsize=7.5, fontweight="bold", color="#B45309")

    # 측면 카메라 B (+X, WD 100, 광축 Z=55.3)
    b_color = "#DC2626" if focus_part == "직교 측면 카메라 A · B" else "#0F766E"
    ax1.add_patch(patches.Rectangle((115, 43.3), 55, 24, facecolor=b_color, edgecolor="black", alpha=0.85))
    ax1.text(142.5, 55.3, "카메라 B\n(WD 100)", ha="center", va="center", color="white", fontsize=7.5, fontweight="bold")

    # 광로 표시
    if show_rays:
        ax1.plot([-95, 0], [155, 55.3], "--", color="#F59E0B", linewidth=1.4, label="45° 입사광")
        ax1.plot([0, 0], [55.3, 195.6], "-.", color="#2563EB", linewidth=1.3, label="C 관찰축(β=0°)")
        ax1.plot([-88, 115], [55.3, 55.3], ":", color="#0D9488", linewidth=1.3, label="A·B 광축(Z=55.3)")

    # ---------------------------------------------------------
    # [패널 2] 섀도 모아레 광로 및 투명 시편 vs 불투명/무광 시편 비교
    # ---------------------------------------------------------
    ax2 = axes[1]
    ax2.set_xlim(-18, 18)
    ax2.set_ylim(-1.2, grating_gap_mm + 2.8)
    ax2.set_title("2. 섀도 모아레 광로 & 투명 시편 투과 원리", fontsize=11, fontweight="bold")
    ax2.set_xlabel("시편 X 위치 (mm)")
    ax2.set_ylabel("상대 높이 (mm)")
    ax2.grid(True, linestyle=":", alpha=0.5)

    # 격자선 그리기
    z_g_rel = grating_gap_mm
    for gx in np.arange(-16, 16.5, 1.0):
        ax2.add_patch(patches.Rectangle((gx - 0.25, z_g_rel), 0.5, 0.22, facecolor="#0F172A"))
    ax2.text(-17, z_g_rel + 0.45, f"Ronchi 격자 (피치 p = 0.25 mm, 위상스텝 {phase_step})", fontsize=8.5, fontweight="bold")

    # 시편 단면 (휨 반영)
    x_fine = np.linspace(-15, 15, 200)
    z_surf = (warpage_mm) * ((x_fine / 15.0) ** 2 - 0.5)

    if specimen_type == "기준 불투명/무광 코팅 시편 (Si/Cu)":
        ax2.fill_between(x_fine, z_surf - 0.35, z_surf, color="#475569", label="불투명/무광 상부면(산란 반사)")
        ax2.fill_between(x_fine, z_surf - 0.70, z_surf - 0.35, color="#D97706", label="하부 Cu 층")
        # 입사광(45도) -> 시편 상면에서 산란 반사 -> 상부 카메라 C 도달
        for rx in [-8, 0, 8]:
            z_hit = np.interp(rx, x_fine, z_surf)
            ax2.annotate("", xy=(rx, z_hit), xytext=(rx - (z_g_rel - z_hit), z_g_rel),
                         arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=1.5))
            ax2.annotate("", xy=(rx, z_g_rel + 1.6), xytext=(rx, z_hit),
                         arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.5))
        ax2.text(0, -1.05, "표면에서 그림자와 빛이 선명하게 산란 → 고대비 모아레 무늬 형성", ha="center", fontsize=8.3, color="#1E3A8A")

    elif specimen_type == "교육용 투명 시편 (무처리 — 투과·이중반사 저대비)":
        ax2.fill_between(x_fine, z_surf - 0.60, z_surf, color="#38BDF8", alpha=0.28, edgecolor="#0284C7", label="투명 시편 (유리/폴리머)")
        # 일부만 약하게 반사되고 대부분 하부로 투과
        for rx in [-8, 0, 8]:
            z_hit = np.interp(rx, x_fine, z_surf)
            ax2.annotate("", xy=(rx, z_hit), xytext=(rx - (z_g_rel - z_hit), z_g_rel),
                         arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=1.5))
            # 하부 투과 광선
            ax2.annotate("", xy=(rx + 0.9, z_hit - 0.9), xytext=(rx, z_hit),
                         arrowprops=dict(arrowstyle="->", color="#EF4444", lw=1.3, ls="--"))
            # 약한 상부 반사
            ax2.annotate("", xy=(rx, z_g_rel + 1.4), xytext=(rx, z_hit),
                         arrowprops=dict(arrowstyle="->", color="#93C5FD", lw=1.0, ls=":"))
        ax2.text(0, -1.05, "빛이 시편을 투과·하부 반사하여 상부 무늬 대비 급감 (교육용 비교 포인트)", ha="center", fontsize=8.3, color="#B91C1C")

    else:  # 투명 시편 + 얇은 백색 무광 코팅 적용
        ax2.fill_between(x_fine, z_surf - 0.60, z_surf, color="#38BDF8", alpha=0.28, edgecolor="#0284C7", label="투명 시편 본체")
        ax2.plot(x_fine, z_surf + 0.03, color="#F8FAFC", linewidth=3.5)
        ax2.plot(x_fine, z_surf + 0.03, "--", color="#0F172A", linewidth=1.2, label="상면 백색 무광 코팅")
        for rx in [-8, 0, 8]:
            z_hit = np.interp(rx, x_fine, z_surf) + 0.03
            ax2.annotate("", xy=(rx, z_hit), xytext=(rx - (z_g_rel - z_hit), z_g_rel),
                         arrowprops=dict(arrowstyle="->", color="#F59E0B", lw=1.5))
            ax2.annotate("", xy=(rx, z_g_rel + 1.6), xytext=(rx, z_hit),
                         arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.5))
        ax2.text(0, -1.05, "상면 무광 코팅으로 투과 억제 → 상부 섀도 모아레 복원 가능", ha="center", fontsize=8.3, color="#047857")

    ax2.legend(loc="upper right", fontsize=7.8)

    # ---------------------------------------------------------
    # [패널 3] 시편 조건별 상부 카메라 C 관측 모아레 무늬 차이
    # ---------------------------------------------------------
    ax3 = axes[2]
    g1d = np.linspace(-15, 15, 160)
    Xg, Yg = np.meshgrid(g1d, g1d)
    Zg = warpage_mm * ((Xg**2 + Yg**2) / (15.0**2) - 0.5)
    phase = (2.0 * np.pi / 0.25) * Zg + 0.5 * np.pi * int(phase_step)

    if specimen_type == "기준 불투명/무광 코팅 시편 (Si/Cu)":
        contrast = 0.92
        bg_offset = 0.50
        sub_label = "고대비 간섭 무늬 (정상 복원)"
    elif specimen_type == "교육용 투명 시편 (무처리 — 투과·이중반사 저대비)":
        # 투과 및 하부 이중 반사로 대비가 크게 떨어지고 위상 오차 섞임
        contrast = 0.20
        bg_offset = 0.68
        phase_back = (2.0 * np.pi / 0.25) * (Zg - 0.60) + 0.5 * np.pi * int(phase_step)
        img = bg_offset + 0.5 * contrast * np.cos(phase) + 0.08 * np.cos(phase_back)
        img = np.clip(img, 0.0, 1.0)
        sub_label = "저대비 + 하부 이중반사 노이즈"
    else:
        contrast = 0.86
        bg_offset = 0.52
        sub_label = "무광 코팅 보정 후 무늬 복원"

    if specimen_type != "교육용 투명 시편 (무처리 — 투과·이중반사 저대비)":
        img = np.clip(bg_offset + 0.5 * contrast * np.cos(phase), 0.0, 1.0)

    im3 = ax3.imshow(img, extent=[-15, 15, -15, 15], origin="lower", cmap="gray", vmin=0.0, vmax=1.0)
    ax3.set_title(f"3. 카메라 C 관측 무늬 ({sub_label})", fontsize=10.5, fontweight="bold")
    ax3.set_xlabel("X (mm)")
    ax3.set_ylabel("Y (mm)")
    plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04, label="센서 명암비")

    plt.tight_layout()
    plt.show()

    # 선택 부품 상세 사양 및 역할 출력
    info = COMPONENT_INFO[focus_part]
    print(f"[선택 모듈] {focus_part}")
    print(f"  · 설계 치수/사양: {info['spec']}")
    print(f"  · 계측·구조 역할: {info['role']}")


# 대화형 위젯 연결
w_part = widgets.Dropdown(
    options=list(COMPONENT_INFO.keys()),
    value="전체 보기",
    description="부품 강조",
)
w_spec_type = widgets.Dropdown(
    options=[
        "기준 불투명/무광 코팅 시편 (Si/Cu)",
        "교육용 투명 시편 (무처리 — 투과·이중반사 저대비)",
        "교육용 투명 시편 + 백색 무광 코팅 적용",
    ],
    value="기준 불투명/무광 코팅 시편 (Si/Cu)",
    description="시편 유형",
)
w_gap = widgets.FloatSlider(value=3.0, min=1.5, max=5.0, step=0.1, description="격자간극(mm)")
w_phase = widgets.Dropdown(
    options=[("0 (0°)", 0), ("1 (90°)", 1), ("2 (180°)", 2), ("3 (270°)", 3)],
    value=0,
    description="위상스텝",
)
w_warp = widgets.FloatSlider(value=0.96, min=0.0, max=1.50, step=0.05, description="시편휨(mm)")
w_rays = widgets.Checkbox(value=True, description="광로·광축 표시")

ui_core2 = widgets.interactive(
    draw_core2_visualization,
    focus_part=w_part,
    specimen_type=w_spec_type,
    grating_gap_mm=w_gap,
    phase_step=w_phase,
    warpage_mm=w_warp,
    show_rays=w_rays,
)

display(ui_core2)
