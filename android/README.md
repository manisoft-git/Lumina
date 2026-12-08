# 📱 Lumina Android App (`Lumina.apk`)

Native Android application for **Lumina — Cognitive Talent Discovery & Competitive Esports Platform**.

## Features
- **All 21 Cognitive & Strategy Arenas** including **NeuroCanvas Drawing Cognitive Area**, **NeuroFocus**, **LogicGate**, **CipherQuest**, **NeuroBeat**, **3D Spatial Rotation**, **Chess**, **Math Sprint**, and **Speed Typing**.
- **Cloud + Zero-Cloud LAN Auto-Discovery**: Automatically connects to `https://manisoft-lumina-a6sk.onrender.com`, detects local Termux/LAN servers (`http://127.0.0.1:8080`), and lets schools switch to any offline classroom router URL.
- **Native NeuroCanvas Export & Academic Printing**: Saves PNG drawings from NeuroCanvas directly into `Downloads/Lumina/` and bridges Dossiers/Certificates to Android's native `PrintManager`.
- **Full Web Audio Support**: Zero-gesture Web Audio playback for NeuroBeat, 432Hz Focus Soundscapes, and Spelling Bee phonetics.

## Build Instructions
```bash
cd android
gradle assembleRelease
```
Automated CI builds signed `Lumina.apk` via `.github/workflows/build-android-apk.yml`.
