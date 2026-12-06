
#include <Arduino.h>
#include <ESP32Servo.h>

// -----------------------------
// PIN DEFINITIONS
// -----------------------------

#define ENA 25
#define IN1 26
#define IN2 27

#define ENCODER_A 13
#define ENCODER_B 15

#define POT_PIN 34

#define SERVO1_PIN 4  // Sorting servo
#define SERVO2_PIN 12 // Screw stopper

#define COUNTS_PER_REV 1176.0f

// -----------------------------
// PWM SETTINGS
// -----------------------------

#define MOTOR_FREQ 5000
#define MOTOR_RES 8
#define MOTOR_PWM_CHANNEL 8

const int SERVO_MIN_US = 500;
const int SERVO_MAX_US = 2400;

// -----------------------------
// SERVO POSITIONS
// -----------------------------

const int SORT_GOOD = 110;
const int SORT_BAD = 30;

const int STOPPER_RELEASED = 90;
const int STOPPER_BLOCKING = 180;

Servo servo1;
Servo servo2;

int servo1Angle = SORT_GOOD;
int servo2Angle = STOPPER_RELEASED;

// -----------------------------
// MOTOR VARIABLES
// -----------------------------

bool motorON = false;

int motorSpeed = 0;
int potValue = 0;
int pwmPercent = 0;

const float MAX_RPM = 150.0f;

float targetRPM = 0.0f;
float actualRPM = 0.0f;
float beltVelocity = 0.0f;

// -----------------------------
// PID VARIABLES
// -----------------------------

float Kp = 1.0f;
float Ki = 0.5f;
float Kd = 0.01f;

float pidError = 0.0f;
float previousError = 0.0f;
float integral = 0.0f;
float derivative = 0.0f;

float pidOutput = 0.0f;

const float sampleTime = 0.1f;
const int MIN_START_PWM = 0;

// -----------------------------
// ENCODER VARIABLES
// -----------------------------

volatile uint32_t encoderCount = 0;
uint32_t previousCount = 0;

// -----------------------------
// HARDWARE TIMER
// -----------------------------

hw_timer_t *pidTimer = nullptr;
volatile bool pidTimerFlag = false;

// -----------------------------
// ENCODER INTERRUPT
// -----------------------------

void IRAM_ATTR encoderISR() {
  encoderCount++;
}

// -----------------------------
// TIMER INTERRUPT
// -----------------------------

void IRAM_ATTR onPIDTimer() {
  pidTimerFlag = true;
}

// -----------------------------
// RESET PID
// -----------------------------

void resetPID() {
  integral = 0.0f;
  previousError = 0.0f;
  derivative = 0.0f;
  pidOutput = 0.0f;
  motorSpeed = 0;
}

// -----------------------------
// MOTOR CONTROL
// -----------------------------

void stopMotor() {
  ledcWrite(ENA, 0);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  resetPID();
}

void startMotor() {
  motorON = true;
  resetPID();
}

void updatePID() {

  noInterrupts();
  uint32_t currentCount = encoderCount;
  interrupts();

  uint32_t deltaCount = currentCount - previousCount;
  previousCount = currentCount;

  actualRPM =
      (deltaCount * 60.0f) /
      (COUNTS_PER_REV * sampleTime);

  beltVelocity = (0.15f * actualRPM) / 60.0f;

  if (!motorON || targetRPM <= 0.0f) {
    stopMotor();
    return;
  }

  pidError = targetRPM - actualRPM;

  integral += pidError * sampleTime;
  integral = constrain(integral, -300.0f, 300.0f);

  derivative =
      (pidError - previousError) / sampleTime;

  pidOutput =
      Kp * pidError +
      Ki * integral +
      Kd * derivative;

  pidOutput = constrain(pidOutput, 0.0f, 255.0f);

  motorSpeed = (int)pidOutput;

  if (MIN_START_PWM > 0 &&
      actualRPM < 1.0f &&
      targetRPM > 0.0f &&
      motorSpeed > 0) {

    motorSpeed = max(motorSpeed, MIN_START_PWM);
  }

  previousError = pidError;

  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);

  ledcWrite(ENA, motorSpeed);
}

// -----------------------------
// POTENTIOMETER
// -----------------------------

void updatePotentiometer() {

  potValue = analogRead(POT_PIN);

  if (potValue < 80) {
    targetRPM = 0.0f;
  } else {
    targetRPM =
        (potValue - 80) *
        MAX_RPM / (4095.0f - 80.0f);
  }

  targetRPM = constrain(targetRPM, 0.0f, MAX_RPM);
}

// -----------------------------
// SERVO CONTROL
// -----------------------------

void blockNextScrew() {
  servo2Angle = STOPPER_BLOCKING;
  servo2.write(servo2Angle);
}

void releaseNextScrew() {
  servo2Angle = STOPPER_RELEASED;
  servo2.write(servo2Angle);
}

void sortGood() {
  servo1Angle = SORT_GOOD;
  servo1.write(servo1Angle);
}

void sortBad() {
  servo1Angle = SORT_BAD;
  servo1.write(servo1Angle);
}

void resetSortingServo() {
  servo1Angle = SORT_GOOD;
  servo1.write(servo1Angle);
}

// -----------------------------
// SERIAL COMMAND HANDLER
// -----------------------------

void handleSerial() {

  if (!Serial.available()) {
    return;
  }

  String command = Serial.readStringUntil('\n');
  command.trim();

  if (command == "STOP") {

    // Stop conveyor
    motorON = false;
    stopMotor();

    // Prevent the next screw from entering
    blockNextScrew();

    delay(300);

    Serial.println("STOPPED");
  }

  else if (command == "GOOD") {

    Serial.println("SORTING GOOD");

    sortGood();

    delay(300);

    releaseNextScrew();
    startMotor();

    // Allow screw to pass the sorting gate
    delay(1000);

    resetSortingServo();

    Serial.println("READY");
  }

  else if (command == "BAD") {

    Serial.println("SORTING BAD");

    sortBad();

    delay(300);

    releaseNextScrew();
    startMotor();

    // Allow screw to pass the sorting gate
    delay(1000);

    resetSortingServo();

    Serial.println("READY");
  }
}

// -----------------------------
// SETUP
// -----------------------------

void setup() {

  Serial.begin(115200);
  Serial.setTimeout(50);

  delay(1000);

  Serial.println("ESP32 STARTING");

  // Motor pins
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);

  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);

  // Encoder
  pinMode(ENCODER_A, INPUT_PULLUP);
  pinMode(ENCODER_B, INPUT_PULLUP);

  attachInterrupt(
      digitalPinToInterrupt(ENCODER_A),
      encoderISR,
      CHANGE
  );

  // Potentiometer
  pinMode(POT_PIN, INPUT);
  analogReadResolution(12);

  // Servos
  ESP32PWM::allocateTimer(0);

  servo1.setPeriodHertz(50);
  servo2.setPeriodHertz(50);

  servo1.attach(SERVO1_PIN, SERVO_MIN_US, SERVO_MAX_US);
  servo2.attach(SERVO2_PIN, SERVO_MIN_US, SERVO_MAX_US);

  servo1.write(SORT_GOOD);
  servo2.write(STOPPER_RELEASED);

  delay(500);

  // Motor PWM
  bool motorPWM = ledcAttachChannel(
      ENA,
      MOTOR_FREQ,
      MOTOR_RES,
      MOTOR_PWM_CHANNEL
  );

  if (!motorPWM) {
    Serial.println("Motor PWM setup failed!");
    while (true) {
      delay(1000);
    }
  }

  ledcWrite(ENA, 0);

  // PID timer
  pidTimer = timerBegin(1000000);

  if (pidTimer == nullptr) {
    Serial.println("Timer setup failed!");
    while (true) {
      delay(1000);
    }
  }

  timerAttachInterrupt(pidTimer, &onPIDTimer);

  timerAlarm(
      pidTimer,
      100000,
      true,
      0
  );

  Serial.println("SYSTEM READY");
  Serial.println("Waiting for Raspberry Pi commands");
}

// -----------------------------
// MAIN LOOP
// -----------------------------

void loop() {

  // Receive commands from Raspberry Pi
  handleSerial();

  // Read motor speed setting
  updatePotentiometer();

  // Motor state
  if (!motorON) {
    stopMotor();
  }

  // PID update every 100 ms
  bool runPID = false;

  noInterrupts();

  if (pidTimerFlag) {
    pidTimerFlag = false;
    runPID = true;
  }

  interrupts();

  if (runPID) {
    updatePID();
  }

  delay(5);
}
