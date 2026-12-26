// 50 Hz sine PWM for the IR2104 inverter legs (Arduino Uno, 16 MHz).
// D9  -> IN (pin 2) of leg a.  D10 -> IN of leg b (only for a full bridge).
// IR2104 generates the complementary gate signal and dead time itself.
// Arduino GND must be connected to the power-board GND.
#include <avr/interrupt.h>
#include <math.h>

const uint16_t TOP = 800;          // 16 MHz / (2*800) = 10 kHz carrier
const uint8_t  N   = 200;          // 10 kHz / 50 Hz
const float    M   = 0.8;          // modulation index
uint16_t duty[N];

void setup() {
  for (uint8_t k = 0; k < N; k++)
    duty[k] = (uint16_t)(TOP * 0.5 * (1.0 + M * sin(2.0 * PI * k / N)));
  pinMode(9, OUTPUT);
  pinMode(10, OUTPUT);
  cli();
  TCCR1A = _BV(COM1A1) | _BV(COM1B1) | _BV(WGM11);
  TCCR1B = _BV(WGM13) | _BV(CS10);   // mode 10: phase-correct PWM, TOP = ICR1, no prescaler
  ICR1 = TOP;
  OCR1A = TOP / 2;
  OCR1B = TOP / 2;
  TIMSK1 = _BV(TOIE1);
  sei();
}

ISR(TIMER1_OVF_vect) {
  static uint8_t k = 0;
  OCR1A = duty[k];
  OCR1B = TOP - duty[k];             // 180 degrees: unipolar full bridge
  if (++k >= N) k = 0;
}

void loop() {}
