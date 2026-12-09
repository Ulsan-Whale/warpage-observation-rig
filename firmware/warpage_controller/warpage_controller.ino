// warpage_controller.ino — U1 firmware entry point (pin map: drawing WR-E01)
//
// Libraries (Arduino Library Manager): "Adafruit MAX31865 library", "Adafruit MAX31856 library".
// Control and interlock logic live in controller_core.cpp and are covered by test/test_core.cpp.
// This glue file has not been flashed to hardware yet: check pin polarity against the wired
// switches before the first heated run, with the heater leads disconnected.
//
// Serial 115200, one command per line:
//   START <target_C> <ramp_C_per_min> <block_limit_C> <P|PI>     e.g.  START 245 15 285 PI
//   STOP          heater off, back to idle
//   RESET         clear a latched trip (only when cause removed and block, specimen <= 45 C)
// Telemetry, 1 line per second, same column names as the simulator CSV where they overlap:
//   time_min,target_C,control,block_cmd_C,block_CH1_C,specimen_CH3_C,duty,state,trip_cause

#include <SPI.h>
#include <Adafruit_MAX31865.h>
#include <Adafruit_MAX31856.h>
#include "controller_core.h"

// ---- pins (WR-E01)
const uint8_t PIN_SSR = 9;        // SSR1 IN+
const uint8_t PIN_K1_AUX = 2;     // K1 23-24 NO to GND: LOW = safety chain closed
const uint8_t PIN_ESTOP_AUX = 3;  // S1 aux NC to GND: HIGH = pressed or wire broken
const uint8_t PIN_DOOR_AUX = 4;   // S2 aux NC to GND (closed when door shut): HIGH = open
const uint8_t CS_RTD = 10;        // U2 MAX31865
const uint8_t CS_TC = 8;          // U3 MAX31856

const float RREF = 430.0f, RNOMINAL = 100.0f;   // Adafruit PT100 board values
const unsigned long CONTROL_MS = 1000;          // control period = SSR time-proportioning window

Adafruit_MAX31865 rtd(CS_RTD);
Adafruit_MAX31856 tc(CS_TC);
wr::ControlCore core;
wr::Params params;
wr::Output out{0, 25, 25, wr::State::Idle, wr::Fault::None};
unsigned long windowStart = 0;
String line;

static const char* stateName(wr::State s) { return s == wr::State::Running ? "RUN" : s == wr::State::Tripped ? "TRIP" : "IDLE"; }
static const char* faultName(wr::Fault f) {
  switch (f) {
    case wr::Fault::EStop: return "estop";
    case wr::Fault::Door: return "door";
    case wr::Fault::Sensor: return "sensor";
    case wr::Fault::OverTemp: return "overtemp";
    default: return "";
  }
}

wr::Inputs readInputs() {
  wr::Inputs in;
  uint8_t rf = rtd.readFault();
  in.t_block = rtd.temperature(RNOMINAL, RREF);
  in.block_ok = (rf == 0);
  if (rf) rtd.clearFault();
  in.t_spec = tc.readThermocoupleTemperature();
  in.spec_ok = (tc.readFault() == 0);
  in.estop = digitalRead(PIN_ESTOP_AUX) == HIGH;
  in.door_open = digitalRead(PIN_DOOR_AUX) == HIGH;
  in.chain_ok = digitalRead(PIN_K1_AUX) == LOW;
  return in;
}

// AVR libc's default scanf omits float conversions.
static bool nextNumber(const char*& cursor, float& value) {
  while (*cursor == ' ') ++cursor;
  char* end;
  value = strtod(cursor, &end);
  if (end == cursor || *end != ' ' || !isfinite(value)) return false;
  cursor = end;
  return true;
}

void handleCommand(const String& cmd, const wr::Inputs& in) {
  if (cmd.startsWith("START ")) {
    float t, r, l;
    const char* fields = cmd.c_str() + 5;
    bool valid = nextNumber(fields, t) && nextNumber(fields, r) && nextNumber(fields, l);
    while (*fields == ' ') ++fields;
    if (valid && (!strcmp(fields, "P") || !strcmp(fields, "PI"))) {
      params.target_C = t; params.ramp_C_per_min = r; params.block_limit_C = l;
      params.soft_trip_C = l + 25.0f;     // TL1 hardware limit is set above this
      params.mode = (!strcmp(fields, "PI")) ? wr::Mode::ProportionalIntegral : wr::Mode::P;
      core.start(params, in.t_spec);
      Serial.println(core.state() == wr::State::Running ? "# started" : "# rejected: reset trip first");
    } else {
      Serial.println("# usage: START <target> <ramp> <limit> <P|PI>");
    }
  } else if (cmd == "STOP") {
    core.stop(); Serial.println("# stopped");
  } else if (cmd == "RESET") {
    Serial.println(core.requestReset(in) ? "# reset ok, heater off" : "# reset refused: cause present or above 45 C");
  }
}

void setup() {
  pinMode(PIN_SSR, OUTPUT); digitalWrite(PIN_SSR, LOW);
  pinMode(PIN_K1_AUX, INPUT_PULLUP);
  pinMode(PIN_ESTOP_AUX, INPUT_PULLUP);
  pinMode(PIN_DOOR_AUX, INPUT_PULLUP);
  Serial.begin(115200);
  rtd.begin(MAX31865_3WIRE);
  tc.begin(); tc.setThermocoupleType(MAX31856_TCTYPE_K); tc.setConversionMode(MAX31856_CONTINUOUS);
  Serial.println("time_min,target_C,control,block_cmd_C,block_CH1_C,specimen_CH3_C,duty,state,trip_cause");
  windowStart = millis();
}

void loop() {
  unsigned long now = millis();
  if (now - windowStart >= CONTROL_MS) {
    windowStart += CONTROL_MS;
    wr::Inputs in = readInputs();
    while (Serial.available()) {
      char ch = Serial.read();
      if (ch == '\n' || ch == '\r') { if (line.length()) { line.trim(); handleCommand(line, in); line = ""; } }
      else if (line.length() < 64) line += ch;
    }
    out = core.step(in, CONTROL_MS / 1000.0f);
    Serial.print(core.elapsed_s() / 60.0f, 3); Serial.print(',');
    Serial.print(out.ramp_ref_C, 2); Serial.print(',');
    Serial.print(params.mode == wr::Mode::ProportionalIntegral ? "PI" : "P"); Serial.print(',');
    Serial.print(out.block_cmd_C, 2); Serial.print(',');
    Serial.print(in.t_block, 2); Serial.print(',');
    Serial.print(in.t_spec, 2); Serial.print(',');
    Serial.print(out.duty, 3); Serial.print(',');
    Serial.print(stateName(out.state)); Serial.print(',');
    Serial.println(faultName(out.cause));
  }
  // time-proportioning output: SSR on for duty × window
  bool on = (out.state == wr::State::Running) && (millis() - windowStart) < (unsigned long)(out.duty * CONTROL_MS);
  digitalWrite(PIN_SSR, on ? HIGH : LOW);
}
