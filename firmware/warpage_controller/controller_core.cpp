#include "controller_core.h"
#include <math.h>

namespace wr {

static float clampf(float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); }

void ControlCore::start(const Params& p, float t_spec_now) {
  if (state_ == State::Tripped) return;  // a latched trip must be reset first
  p_ = p;
  state_ = State::Running;
  cause_ = Fault::None;
  t_s_ = 0;
  ref0_ = isnan(t_spec_now) ? 25.0f : t_spec_now;
  i_outer_ = 0;
  i_inner_ = 0;
}

void ControlCore::stop() {
  if (state_ == State::Running) state_ = State::Idle;
  i_outer_ = i_inner_ = 0;
}

Fault ControlCore::detect(const Inputs& in) const {
  if (in.estop) return Fault::EStop;
  if (in.door_open) return Fault::Door;
  if (!in.block_ok || !in.spec_ok || isnan(in.t_block) || isnan(in.t_spec)) return Fault::Sensor;
  if (in.t_block >= p_.soft_trip_C) return Fault::OverTemp;
  // K1 dropped without E-stop or door: the independent limiter TL1 has opened the chain.
  if (!in.chain_ok) return Fault::OverTemp;
  return Fault::None;
}

void ControlCore::trip(Fault f) {
  state_ = State::Tripped;
  cause_ = f;
  i_outer_ = i_inner_ = 0;
}

bool ControlCore::requestReset(const Inputs& in) {
  if (state_ != State::Tripped) return false;
  if (detect(in) != Fault::None) return false;                 // cause still present
  if (in.t_block > COOL_OK_C || in.t_spec > COOL_OK_C) return false;  // not cool yet
  state_ = State::Idle;                                        // heater stays off until START
  cause_ = Fault::None;
  return true;
}

Output ControlCore::step(const Inputs& in, float dt_s) {
  Output o{0.0f, 25.0f, 25.0f, state_, cause_};
  if (state_ == State::Running) {
    Fault f = detect(in);
    if (f != Fault::None) trip(f);
  }
  if (state_ != State::Running) {
    o.state = state_;
    o.cause = cause_;
    return o;  // duty 0
  }

  t_s_ += dt_s;
  // ramp reference from the specimen temperature at START
  float ref = ref0_ + p_.ramp_C_per_min * t_s_ / 60.0f;
  if ((p_.ramp_C_per_min >= 0 && ref > p_.target_C) || (p_.ramp_C_per_min < 0 && ref < p_.target_C)) ref = p_.target_C;
  const bool ramp_done = ref == p_.target_C;

  // ---- outer loop (CH3) -> block command, same law as the simulator
  float err = ref - in.t_spec, cmd;
  if (p_.mode == Mode::ProportionalIntegral) {
    if (ramp_done && fabsf(err) <= I_BAND) {
      float next = i_outer_ + KI_PI * err * dt_s;
      float raw_next = ref + KP_PI * err + next;
      // conditional integration: stop at the limits unless the error unwinds it
      if ((raw_next <= p_.block_limit_C || err < 0) && (raw_next >= 25.0f || err > 0)) i_outer_ = next;
    }
    cmd = ref + KP_PI * err + i_outer_;
  } else {
    cmd = ref + OFFSET_P + KP_P * err;
  }
  cmd = clampf(cmd, 25.0f, p_.block_limit_C);

  // ---- inner loop (CH1) -> duty
  float e_in = cmd - in.t_block;
  float u = KP_IN * e_in + i_inner_;
  float next_i = i_inner_ + KI_IN * e_in * dt_s;
  float u_next = KP_IN * e_in + next_i;
  if ((u_next < 1.0f || e_in < 0) && (u_next > 0.0f || e_in > 0)) {
    i_inner_ = next_i;
    u = u_next;
  }
  o.duty = clampf(u, 0.0f, 1.0f);
  o.block_cmd_C = cmd;
  o.ramp_ref_C = ref;
  o.state = state_;
  o.cause = cause_;
  return o;
}

}  // namespace wr
