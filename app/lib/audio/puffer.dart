/// Tonwerte je Mischvorgang. Außerhalb des Browsers mischt ein eigener Thread; der große Puffer weckt das Gerät seltener
/// und übersteht es, wenn die Karte den Prozessor gerade auslastet.
const buffer = 2048;
