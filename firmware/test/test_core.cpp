// Host tests for controller_core (g++ -std=c++17 test_core.cpp ../warpage_controller/controller_core.cpp)
// Plant: Al block 175 J/K, 3.6 K/W to ambient, 2 × 50 W heaters; specimen follows
// 25 + 0.90 (T_block − 25) with τ = 115 s (the lift-off case of the browser simulator).
#include "../warpage_controller/controller_core.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>

using namespace wr;

static int fails = 0;
#define CHECK(cond, ...) do { if (!(cond)) { std::printf("FAIL %s:%d  ", __FILE__, __LINE__); std::printf(__VA_ARGS__); std::printf("\n"); ++fails; } } while (0)

struct Plant {
  double tb = 25, ts = 25;
  void step(double duty, double dt) {
    const double C = 175.0, R = 3.6, P = 100.0;
    tb += dt * (P * duty - (tb - 25.0) / R) / C;
    ts += ((25.0 + 0.90 * (tb - 25.0)) - ts) * (1 - std::exp(-dt / 115.0));
  }
};

static Inputs ok(const Plant& pl) { return Inputs{(float)pl.tb, (float)pl.ts, true, true, false, false, true}; }

struct RunResult { double end_ts, max_ts, max_tb; };

static RunResult run(Mode m, float target, float ramp, float limit, double minutes) {
  ControlCore c; Plant pl; Params p;
  p.target_C = target; p.ramp_C_per_min = ramp; p.block_limit_C = limit; p.soft_trip_C = limit + 40; p.mode = m;
  c.start(p, (float)pl.ts);
  RunResult r{0, 0, 0};
  for (int i = 0; i < (int)(minutes * 60); ++i) {
    Output o = c.step(ok(pl), 1.0f);
    pl.step(o.duty, 1.0);
    if (pl.ts > r.max_ts) r.max_ts = pl.ts;
    if (pl.tb > r.max_tb) r.max_tb = pl.tb;
  }
  r.end_ts = pl.ts;
  return r;
}

int main() {
  // 1. P mode keeps the simulator's steady-state offsets (cross-check with sim.html)
  RunResult p245 = run(Mode::P, 245, 15, 285, 90);
  CHECK(std::fabs(p245.end_ts - 236.78) < 0.3, "P reflow steady %.2f (sim 236.78)", p245.end_ts);
  RunResult p150 = run(Mode::P, 150, 10, 200, 90);
  CHECK(std::fabs(p150.end_ts - 147.79) < 0.3, "P 150 steady %.2f (sim 147.79)", p150.end_ts);
  RunResult p85 = run(Mode::P, 85, 10, 150, 90);
  CHECK(std::fabs(p85.end_ts - 86.89) < 0.3, "P 85 steady %.2f (sim 86.89)", p85.end_ts);

  // 2. PI mode removes the offset without large overshoot
  RunResult i245 = run(Mode::ProportionalIntegral, 245, 15, 285, 45);
  CHECK(std::fabs(i245.end_ts - 245) < 0.5, "PI reflow end %.2f", i245.end_ts);
  CHECK(i245.max_ts - 245 < 3.0, "PI reflow overshoot %.2f", i245.max_ts - 245);
  CHECK(i245.max_tb <= 285 + 1.0, "block above limit %.2f", i245.max_tb);
  RunResult i150 = run(Mode::ProportionalIntegral, 150, 10, 200, 45);
  CHECK(std::fabs(i150.end_ts - 150) < 0.5, "PI 150 end %.2f", i150.end_ts);
  RunResult i85 = run(Mode::ProportionalIntegral, 85, 10, 150, 45);
  CHECK(std::fabs(i85.end_ts - 85) < 0.5, "PI 85 end %.2f", i85.end_ts);
  CHECK(i85.max_ts - 85 < 3.0, "PI 85 overshoot %.2f", i85.max_ts - 85);

  // 3. Unreachable target: anti-windup keeps duty and block bounded
  RunResult sat = run(Mode::ProportionalIntegral, 300, 15, 285, 60);
  CHECK(sat.max_tb <= 286.0, "saturated block %.2f", sat.max_tb);

  // 4. E-stop: immediate heater off, latch, reset only after cause cleared and cool
  {
    ControlCore c; Plant pl; Params p; p.target_C = 85; p.block_limit_C = 150; p.soft_trip_C = 190; p.mode = Mode::ProportionalIntegral;
    c.start(p, 25);
    for (int i = 0; i < 600; ++i) { Output o = c.step(ok(pl), 1); pl.step(o.duty, 1); }
    Inputs in = ok(pl); in.estop = true;
    Output o = c.step(in, 1);
    CHECK(o.duty == 0.0f && c.state() == State::Tripped && c.cause() == Fault::EStop, "estop trip");
    in.estop = false;
    CHECK(!c.requestReset(ok(pl)), "reset accepted while hot (block %.1f)", pl.tb);
    c.start(p, (float)pl.ts);
    CHECK(c.state() == State::Tripped, "START must not clear a latched trip");
    int s = 0;
    for (; s < 4 * 3600 && (pl.tb > 45 || pl.ts > 45); ++s) { Output q = c.step(ok(pl), 1); CHECK(q.duty == 0.0f, "duty while tripped"); pl.step(0, 1); }
    Inputs pressed = ok(pl); pressed.estop = true;
    CHECK(!c.requestReset(pressed), "reset accepted with E-stop still pressed");
    CHECK(c.requestReset(ok(pl)), "reset refused after cooling (%.1f / %.1f)", pl.tb, pl.ts);
    Output q = c.step(ok(pl), 1);
    CHECK(c.state() == State::Idle && q.duty == 0.0f, "heater must stay off after reset");
    std::printf("info: cooling from E-stop at 10 min to 45 C took %.1f min\n", s / 60.0);
  }

  // 5. Sensor loss and K1 dropped by the independent limiter
  {
    ControlCore c; Plant pl; Params p; c.start(p, 25);
    Inputs in = ok(pl); in.t_spec = NAN;
    c.step(in, 1);
    CHECK(c.cause() == Fault::Sensor, "sensor NaN -> fault 3");
    ControlCore d; d.start(p, 25);
    Inputs k = ok(pl); k.chain_ok = false;
    d.step(k, 1);
    CHECK(d.cause() == Fault::OverTemp, "K1 drop -> fault 4");
    ControlCore e; e.start(p, 25);
    Inputs dr = ok(pl); dr.door_open = true;
    e.step(dr, 1);
    CHECK(e.cause() == Fault::Door, "door -> fault 2");
  }

  std::printf("P  245: %.2f   PI 245: %.2f (max %.2f)   P 150: %.2f   PI 150: %.2f   P 85: %.2f   PI 85: %.2f (max %.2f)\n",
              p245.end_ts, i245.end_ts, i245.max_ts, p150.end_ts, i150.end_ts, p85.end_ts, i85.end_ts, i85.max_ts);
  std::printf(fails ? "%d FAILED\n" : "all tests passed\n", fails);
  return fails ? 1 : 0;
}
