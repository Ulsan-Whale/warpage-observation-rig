// controller_core.h — Warpage Observation Rig, Rev.C main controller logic (U1 in WR-E01)
//
// Pure C++ (no Arduino headers) so the same code runs on the MCU and in the host tests.
// Two loops in cascade:
//   outer  CH3 specimen temperature  -> block set-point   (P mode = simulator V4 default, PI mode = new)
//   inner  CH1 block temperature     -> heater duty 0..1  (PI with anti-windup)
// plus a latching software interlock. The hardware safety chain (S1, S2, TL1 -> K1) in WR-E01
// is independent of this code: the firmware can only switch SSR1 off/on, never close K1.
#pragma once
#include <stdint.h>

namespace wr {

enum class Mode : uint8_t { P = 0, ProportionalIntegral = 1 };
enum class State : uint8_t { Idle = 0, Running = 1, Tripped = 2 };
enum class Fault : uint8_t { None = 0, EStop = 1, Door = 2, Sensor = 3, OverTemp = 4 };

struct Inputs {
  float t_block;      // CH1 Pt100, °C (NaN if invalid)
  float t_spec;       // CH3 type K, °C (NaN if invalid)
  bool block_ok;      // MAX31865 fault register clear
  bool spec_ok;       // MAX31856 fault register clear
  bool estop;         // true = E-stop pressed (S1 aux)
  bool door_open;     // true = door open (S2 aux)
  bool chain_ok;      // true = K1 energised (K1 23-24 aux closed)
};

struct Params {
  float target_C = 150.0f;   // specimen target
  float ramp_C_per_min = 10.0f;
  float block_limit_C = 175.0f;   // block command upper limit
  float soft_trip_C = 200.0f;     // software over-temperature (TL1 hardware limit is set higher)
  Mode mode = Mode::P;
};

struct Output {
  float duty;          // 0..1 for SSR1 time-proportioning
  float block_cmd_C;   // set-point handed to the inner loop
  float ramp_ref_C;    // current ramp reference for CH3
  State state;
  Fault cause;
};

class ControlCore {
 public:
  // Gains. Outer loop gains are the same numbers as the browser simulator (sim.html).
  static constexpr float KP_P = 0.65f, OFFSET_P = 10.0f;        // P mode
  static constexpr float KP_PI = 2.0f, KI_PI = 0.01f, I_BAND = 10.0f;  // PI mode, KI in 1/s
  // Inner loop: block plant ≈ 3.6 K/W, 175 J/K (τ ≈ 630 s); gains give a closed-loop τ ≈ 140 s.
  static constexpr float KP_IN = 0.0125f;     // duty per K
  static constexpr float KI_IN = 2.0e-5f;     // duty per K·s
  static constexpr float COOL_OK_C = 45.0f;   // door / reset threshold

  void start(const Params& p, float t_spec_now);
  void stop();                                // operator stop: heater off, back to Idle
  bool requestReset(const Inputs& in);        // latch reset; true if accepted
  Output step(const Inputs& in, float dt_s);  // call every dt_s seconds

  State state() const { return state_; }
  Fault cause() const { return cause_; }
  float elapsed_s() const { return t_s_; }

 private:
  Fault detect(const Inputs& in) const;
  void trip(Fault f);

  Params p_{};
  State state_ = State::Idle;
  Fault cause_ = Fault::None;
  float t_s_ = 0, ref0_ = 25.0f;
  float i_outer_ = 0, i_inner_ = 0;
};

}  // namespace wr
