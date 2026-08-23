/*
 * Smart Gloves - Langue des Signes Rwandaise (LSR) -> Kinyarwanda Text to Speech
 * Simule 5 capteurs flex par 5 potentiometres sur Wokwi
 * Pins ADC1 (stables, non perturbes par le WiFi) :
 *   Pouce  -> GPIO36 (VP)   Index -> GPIO39 (VN)
 *   Majeur -> GPIO34        Annulaire -> GPIO35
 *   Auriculaire -> GPIO32
 *
 * Sur la vraie carte : branche le MAX98357A sur GPIO26(BCLK)/GPIO25(LRCLK)/GPIO22(DIN)
 * Le TTS (MAX98357A) n'est pas simule sur Wokwi : le resultat s'affiche ici
 * dans le Serial Monitor. En vrai hardware, active SPEAK_ENABLE ci-dessous.
 */

#define SPEAK_ENABLE 0   // passe a 1 sur la vraie carte avec le MAX98357A

// ---- Pins des capteurs flex (ADC1) ----
const int flexPins[5] = { 36, 39, 34, 35, 32 };
const char* flexNames[5] = { "Pouce", "Index", "Majeur", "Annulaire", "Auriculaire" };

// ---- LEDs de feedback (Wokwi) ----
const int ledOkPin = 26;    // verte  : signe reconnu
const int ledErrPin = 27;   // rouge  : signe inconnu

// ---- Calibration (valeurs min/max de l'ADC pour chaque doigt) ----
int flexMin[5] = { 4095, 4095, 4095, 4095, 4095 };
int flexMax[5] = { 0, 0, 0, 0, 0 };
bool calibrated = false;

// ---- Definition des signes ----
// Chaque signe = pattern de 5 doigts plies (1 = plie, 0 = tendu)
// Ordre : Pouce, Index, Majeur, Annulaire, Auriculaire
struct Sign {
  const char* gesture;
  const char* word;
};

const Sign signs[] = {
  { "11111", "Muraho" },            // poing ferme = Bonjour
  { "00000", "Umunsi mwiza" },      // main ouverte = Bonne journee
  { "01111", "Yego" },              // pouce leve = Oui
  { "10000", "Oya" },               // poing sauf pouce = Non
  { "01000", "Murakoze" },          // index leve = Merci
  { "00111", "Ndakunda" },          // pouce + index = Je t'aime
  { "11000", "Nta" },               // index + majeur = Non/refus
  { "00001", "Mbyine" },            // auriculaire = Petit
  { "10101", "Birakomeye" },        // pouce + majeur + auriculaire = Difficile
};

const int signCount = sizeof(signs) / sizeof(signs[0]);

// ---- Seuils de detection (a ajuster apres calibration) ----
float thresholdPct = 0.30;  // un doigt est "plie" si la valeur est dans les 30% au-dessus du min

void setup() {
  Serial.begin(115200);
  Serial.println("=== Smart Gloves LSR ===");
  Serial.println("Ferme et ouvre chaque doigt pendant la calibration (5s)...");
  pinMode(ledOkPin, OUTPUT);
  pinMode(ledErrPin, OUTPUT);
  digitalWrite(ledOkPin, LOW);
  digitalWrite(ledErrPin, LOW);
}

void loop() {
  if (!calibrated) {
    calibrate();
    return;
  }

  int raw[5];
  for (int i = 0; i < 5; i++) {
    raw[i] = analogRead(flexPins[i]);
  }

  // Construit le pattern binaire : 1 = plie, 0 = tendu
  char pattern[6];
  for (int i = 0; i < 5; i++) {
    int span = flexMax[i] - flexMin[i];
    int value = (span > 50) ? raw[i] - flexMin[i] : 0;
    bool bent = (span > 50) && ((float)value / (float)span > thresholdPct);
    pattern[i] = bent ? '1' : '0';
  }
  pattern[5] = '\0';

  // Affiche les valeurs brutes pour debug
  Serial.print("[RAW] ");
  for (int i = 0; i < 5; i++) Serial.print(raw[i]);
  Serial.print("  Pattern: ");
  Serial.println(pattern);

  const char* result = NULL;
  for (int i = 0; i < signCount; i++) {
    if (strcmp(signs[i].gesture, pattern) == 0) {
      result = signs[i].word;
      break;
    }
  }

  if (result != NULL) {
    Serial.print(">>> SIGNE DETECTE: ");
    Serial.println(result);
    digitalWrite(ledOkPin, HIGH);
    digitalWrite(ledErrPin, LOW);
    speak(result);           // TTS sur vraie carte
  } else {
    Serial.println(">>> Signe inconnu");
    digitalWrite(ledOkPin, LOW);
    digitalWrite(ledErrPin, HIGH);
  }

  delay(600);
}

// Calibration : garde le min et le max de chaque doigt pendant 5 secondes
void calibrate() {
  unsigned long start = millis();
  while (millis() - start < 5000) {
    for (int i = 0; i < 5; i++) {
      int v = analogRead(flexPins[i]);
      if (v < flexMin[i]) flexMin[i] = v;
      if (v > flexMax[i]) flexMax[i] = v;
    }
    delay(20);
  }
  calibrated = true;
  Serial.println("=== Calibration terminee ===");
  Serial.print("MIN: ");
  for (int i = 0; i < 5; i++) Serial.print(flexMin[i]);
  Serial.print("  MAX: ");
  for (int i = 0; i < 5; i++) Serial.print(flexMax[i]);
  Serial.println();
  Serial.println("--- Bouge les potentiometres pour former un signe ---");
}

// Sur la vraie carte : envoie le mot au TTS via I2S (MAX98357A)
// Wokwi ne simule pas le son I2S, le texte s'affiche dans le Serial Monitor.
void speak(const char* word) {
  Serial.print("  [TTS] ");
  Serial.println(word);
#if SPEAK_ENABLE
  // ---- ICI : code TTS reel (voir le guide) ----
  // Exemple avec la librairie ESP32-audioI2S + Google Translate TTS :
  //   Audio audio;
  //   audio.setPinout(26, 25, 22); // BCLK, LRCLK, DIN
  //   audio.connecttospeech(word, "rw"); // "rw" = Kinyarwanda
#endif
}