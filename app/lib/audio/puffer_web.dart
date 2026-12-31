import 'dart:js_interop';

@JS()
external bool? get crossOriginIsolated;

/// Abgeschirmte Seiten (siehe web/abschirmen.js) mischen den Ton in einem eigenen Thread.
/// Sonst mischt der Haupt-Thread zwischen zwei Bildern, dann muss der Puffer ein langsames Bild überbrücken.
final buffer = crossOriginIsolated ?? false ? 2048 : 4096;
