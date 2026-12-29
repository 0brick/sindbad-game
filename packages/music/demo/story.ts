import type { Mood, StingId, ThemeId } from '../src/index.ts'

export interface Line {
  /** Name der Aufnahme: demo/voice/<id>.webm */
  id: string
  text: string
  /** Regieanweisung an die Stimme, auf Englisch, weil das Modell sie so am besten versteht */
  tone: string
  /** Startwert der ausgewählten Aufnahme */
  take: number
  /** Stille nach dem Satz in Sekunden, die Musik kommt so lange nach vorn */
  pause: number
}
export interface Scene {
  theme: ThemeId
  mood: Mood
  sting?: StingId
  /** So lange spielt die Musik allein, bevor der Erzähler einsetzt */
  lead: number
  lines: Line[]
}

const calm = 'calm, slow, intimate storytelling'
const dark = 'quiet, slow, ominous, almost whispering'
const urgent = 'urgent, intense, dramatic, faster'
const warm = 'warm, relieved, with a gentle smile'

/** Sindbads Reise, erzählt über der Musik. Aufnahmen erzeugt render/voice.ts. */
export const story: Scene[] = [
  { theme: 'title', mood: 'calm', lead: 5, lines: [
    { id: 'opening', tone: calm, take: 1, pause: 1.2, text: 'Man erzählt sich in Basra von einem Mann, der siebenmal fortfuhr und siebenmal wiederkam. Sein Name war Sindbad.' },
    { id: 'secret', tone: calm, take: 1, pause: 2.5, text: 'Und dies ist die Reise, über die er nur selten sprach.' },
  ] },
  { theme: 'basra', mood: 'normal', lead: 6, lines: [
    { id: 'harbour', tone: calm, take: 1, pause: 0.8, text: 'Es begann an einem Morgen im Hafen. Zwischen Gewürzsäcken und Teerfässern lag ein kleines Boot, kaum mehr als ein paar Planken und ein geflicktes Segel.' },
    { id: 'question', tone: calm, take: 1, pause: 0.7, text: '»Wohin soll es gehen?«, fragte der Hafenmeister.' },
    { id: 'answer', tone: 'confident, calm, with a gentle smile', take: 1, pause: 3, text: '»Dorthin«, sagte Sindbad, »wo deine Karte aufhört.«' },
  ] },
  { theme: 'unknown-sea', mood: 'calm', lead: 6, lines: [
    { id: 'fog', tone: calm, take: 1, pause: 1.2, text: 'Am dritten Tag verschwand die Küste. Am fünften verschwanden die Vögel. Dann kam der Nebel, und mit ihm eine Stille, in der man das eigene Herz schlagen hörte.' },
    { id: 'beneath', tone: dark, take: 2, pause: 1.5, text: 'Etwas strich unter dem Kiel entlang. Langsam. Und es nahm kein Ende.' },
  ] },
  { theme: 'serpent', mood: 'danger', sting: 'danger', lead: 4.5, lines: [
    { id: 'serpent', tone: urgent, take: 1, pause: 0.6, text: 'Da brach das Wasser auf! Ein Hals stieg empor, höher als jeder Mast, und von seinen Schuppen stürzte das Meer. Die Seeschlange!' },
    { id: 'strike', tone: urgent, take: 1, pause: 3, text: 'Sindbad riss das Ruder herum. Einmal schlug sie zu, und der Mast zersplitterte. Beim zweiten Mal traf sie nur noch Gischt.' },
  ] },
  { theme: 'nhill', mood: 'normal', sting: 'escaped', lead: 7, lines: [
    { id: 'ivory', tone: warm, take: 1, pause: 2.5, text: 'Als die Sonne wiederkam, trieb das Boot vor einer fremden Küste. Dort lag die Stadt des Elfenbeins. Man richtete ihm den Mast auf, man flickte ihm das Segel, und er kaufte, so viel das kleine Boot nur tragen konnte.' },
  ] },
  { theme: 'pirates', mood: 'danger', sting: 'danger', lead: 4.5, lines: [
    { id: 'pirates', tone: 'tense, low, dramatic', take: 1, pause: 0.7, text: 'Doch wer schwer beladen fährt, der fährt nicht lange allein. In der Dämmerung kamen sie. Drei schwarze Segel.' },
    { id: 'threat', tone: 'rough, menacing, loud', take: 1, pause: 0.8, text: '»Deine Ladung oder dein Leben!«, rief ihr Anführer.' },
    { id: 'turn', tone: 'calm, determined, quiet', take: 1, pause: 2, text: 'Sindbad sah ihn lange an. Dann wendete er das Boot und fuhr zurück in den Nebel.' },
  ] },
  { theme: 'unknown-sea', mood: 'calm', lead: 4, lines: [
    { id: 'chase', tone: dark, take: 1, pause: 1.6, text: 'Vier Segel verschwanden im Grau. Nur eines kam wieder heraus.' },
    { id: 'patched', tone: 'quiet, slow, knowing smile', take: 2, pause: 1, text: 'Es war geflickt.' },
  ] },
  { theme: 'victory', mood: 'normal', sting: 'trophy', lead: 8, lines: [
    { id: 'home', tone: warm, take: 1, pause: 1.2, text: 'So kehrte Sindbad heim nach Basra. Reicher als der Kalif, sagen die einen. Die anderen sagen, er habe noch am selben Abend wieder am Kai gestanden und hinausgesehen.' },
  ] },
  { theme: 'title', mood: 'calm', lead: 5, lines: [
    { id: 'ending', tone: calm, take: 1, pause: 6, text: 'Denn das Meer, meine Freunde, gibt niemanden ganz zurück.' },
  ] },
]
