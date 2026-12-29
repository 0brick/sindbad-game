import { scales } from '../render/notation.ts'
import { band, big, darbuka, drum, frame, join, small, tile, type Piece, type Sting } from './piece.ts'

/**
 * Titel: das Sindbad-Motiv. Quintsprung nach oben, kurz über das Ziel hinaus, dann zurück.
 * Es kehrt in Sieg und Trophäe in Dur wieder, im Tod in Moll.
 */
function title(): Piece {
  const key = { tonic: 62, scale: scales.moll, units: 6 }
  const { play, hold, figure } = band(key)
  const a = `1*2 5*3 6 | 5 4 3 4 5*2 | 1'*2 7 6 5*2 | 4*3 3 2*2 | 1*2 5*3 6 | 5 4 3 4 5*2 | 4 3 2 1 #7, 2 | 1*6`
  const b = `5*2 1'*3 2' | 3'*2 2' 1' 7*2 | 1'*2 7 6 5*2 | 6 5 4*4 | 4*2 6*2 5 4 | 3*2 5*2 4 3 | 2*2 3 4 3 2 | 5*4 #6 #7`
  const pa = `1 3 5 | 3 5 7 | 6, 1 3 | 7, 2 4 | 1 3 5 | 3 5 7 | 5, #7, 2 | 1 3 5`
  const pb = `1 3 5 | 3 5 7 | 6, 1 3 | 4, 6, 1 | 4, 6, 1 | 3 5 7 | 5, #7, 2 | 5, #7, 2`
  const prog = join(pa, pb, pa)
  return {
    id: 'title', title: 'Sindbad', bars: 24, key, space: 'see',
    stems: {
      base: [
        figure('harp', prog, "a c a' b' a' c", -26, -12, { pan: 0.3, send: 0.38 }),
        figure('bassPizz', prog, 'a*4 c,*2 | a*6', -27, -24, { send: 0.15 }),
        hold('violas', prog, -31, 0, { pan: 0.2, send: 0.45 }),
        hold('cellos', prog, -31, -12, { pan: -0.2, send: 0.4 }),
        hold('choir', pa, -28, -24, { pan: 0, send: 0.6, from: 16 }),
        drum(small, 'o... | .... | .... | ....', 24, -37, { send: 0.35 }),
      ],
      melody: [
        play('oud', a, -20.5, -12, { pan: -0.1, send: 0.28 }),
        play('erhu', b, -20.5, 0, { pan: 0.1, send: 0.35, from: 8 }),
        play('erhu', a, -20.5, 0, { pan: 0.12, send: 0.35, from: 16 }),
        play('oud', a, -23.5, -12, { pan: -0.3, send: 0.28, from: 16 }),
      ],
      drums: [
        drum(frame, 'B...h.b.h.h. | B...h.b...h.', 24, -27.5, { pan: 0.05, send: 0.3 }),
        drum(small, 'x...x...x.x.', 24, -40, { pan: -0.45, send: 0.15 }),
        drum(small, '..J..j | ......', 24, -38, { pan: 0.4, send: 0.3 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 2 1 | 1 1 1 3 2 #7,', 24), -23, -24, { pan: -0.2, send: 0.3 }),
        hold('celloTrem', tile("1 b2 | 1 3 | 1 b2 | #7, 2", 24), -29, -12, { pan: 0.25, send: 0.45 }),
        play('horn', tile('_*2 5*2 6*2 | 5*6 | _*2 3*2 4*2 | 2*6', 24), -27.5, -12, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G...B.G...B. | G...B.G.B.B.', 24, -25, { send: 0.35 }),
      ],
    },
  }
}

/** Wagnis: Würfeln auf Leben und Tod. Herzschlag und angehaltener Atem. */
function peril(): Piece {
  const key = { tonic: 57, scale: scales.phrygisch, units: 8 }
  const { play, hold } = band(key)
  const a = `1*4 2*4 | 1*6 _*2 | 1*4 4*2 3*2 | 2*6 _*2 | 3*4 5*4 | 4*3 3 2*4 | 3*2 2*2 1*2 7,*2 | 2*6 _*2`
  const b = `5*4 6*4 | 5*6 _*2 | 5*4 1'*2 7*2 | 6*6 _*2 | 4*4 6*4 | 5*3 4 3*4 | 4*2 3*2 2*2 7,*2 | 1*6 _*2`
  return {
    id: 'peril', title: 'Wagnis', bars: 16, key, space: 'nebel',
    stems: {
      base: [
        hold('bass', tile('1 | 1 | 1 | 2', 16), -27, -24, { send: 0.3 }),
        play('harp', tile("1 _ 5 _ 2' _ 1' _ | 1 _ 5 _ 3' _ 2' _", 16), -28, 0, { pan: 0.3, send: 0.5 }),
        hold('violins', tile("1 | 1 | 1 | 7,", 16), -34, 12, { pan: -0.3, send: 0.55 }),
        play('glass', tile("5*8 | _*8", 16), -38, 12, { pan: 0.45, send: 0.6 }),
      ],
      melody: [
        play('ney', join(a, b), -21, 0, { pan: 0, send: 0.45 }),
        play('cellos', b, -26, -12, { pan: -0.25, send: 0.4, from: 8 }),
      ],
      drums: [
        drum(frame, 'b.b.....b.b..... | b.b.....b.b...h.', 16, -26, { pan: 0, send: 0.3 }),
        drum(small, 'C.C.C.C. | C.C.C.CC', 16, -37, { pan: 0.35, send: 0.35 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 1 1 2 1 | 1 1 1 1 3 3 2 2', 16), -23, -12, { pan: -0.2, send: 0.3 }),
        hold('violinTrem', tile("1 2 | 1 3 | 1 4 | 2 b5", 16), -29, 12, { pan: 0.3, send: 0.45 }),
        play('horn', tile('1*4 2*4 | 3*4 2*4 | 1*4 2*4 | 4*8', 16), -27, 0, { pan: 0.25, send: 0.5 }),
        drum({ ...big, ...frame }, 'G.g.B... | G.g.B.BB', 16, -25, { send: 0.35 }),
      ],
    },
  }
}

/** Glücksspiel: Klarinette mit Augenzwinkern, gezupfte Streicher, klappernde Würfel. */
function gamble(): Piece {
  const key = { tonic: 57, scale: scales.hijaz, units: 8 }
  const { play, hold, figure } = band(key)
  const a = `5 _ 5. 6. 5. 4. 3*2 | 4 _ 4. 5. 4. 3. 2*2 | 3 _ 3. 4. 3. 2. 1. 7,. | 1 2 3 4 5*2 _*2 |
             5 _ 5. 6. 5. 4. 3*2 | 6 _ 6. 7. 6. 5. 4*2 | 5. 4. 3. 2. 4. 3. 2. 7,. | 1*2 _ 5. 1'*2 _*2`
  const b = `1'~*2 7. 6. 7~*2 6. 5. | 6~*2 5. 4. 5*4 | 1'~*2 7. 6. 7. 1'. 2'*2 | 1'. 7. 6. 7. 5*4 |
             4. _ 4. 5. 6. 5. 4. 3. | 3. _ 3. 4. 5. 4. 3. 2. | 2. 3. 4. 5. 6. 7. 1'. 2'. | 1'*2 _ 5. 1*2 _*2`
  const prog = join(`1 3 5 | 7, 2 4 | 1 3 5 | 1 3 5 | 1 3 5 | 4, 6, 1 | 7, 2 4 | 1 3 5`,
    `4, 6, 1 | 1 3 5 | 4, 6, 1 | 1 3 5 | 4, 6, 1 | 1 3 5 | 7, 2 4 | 1 3 5`)
  return {
    id: 'gamble', title: 'Glücksspiel', bars: 16, key, space: 'basar',
    stems: {
      base: [
        figure('bassPizz', prog, 'a _ _*2 c, _ _*2 | a _ _*2 c, _ a _', -24, -12, { send: 0.12 }),
        figure('violinPizz', prog, '_*2 b+c. _ _*2 b+c. _ | _*2 b+c. _ _*2 b+c. b+c.', -27, 12, { pan: 0.35, send: 0.2 }),
        figure('cithara', prog, "_ c b' c _ c b' c", -30, 0, { pan: -0.35, send: 0.22 }),
      ],
      melody: [
        play('clarinet', join(a, b), -20.5, 0, { pan: 0.05, send: 0.22 }),
        play('bassoonShort', a, -27, -12, { pan: -0.3, send: 0.2 }),
        play('qanun', b, -26, 12, { pan: -0.3, send: 0.28, from: 8 }),
      ],
      drums: [
        drum(darbuka, 'D..tT..t | D.tDT.tt', 16, -28, { pan: 0.1, send: 0.15 }),
        drum(small, '......C.....C.CC | ............C.C.', 16, -34, { pan: 0.35, send: 0.25 }),
        drum(small, '..x...x.', 16, -38, { pan: -0.45, send: 0.1 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 2 1 1 7, | 1 1 1 1 4 3 2 7,', 16), -23, -12, { pan: -0.2, send: 0.2 }),
        hold('violinTrem', tile('1 2 | 1 2 | 1 4 | 7, 2', 16), -30, 12, { pan: 0.3, send: 0.35 }),
        play('tuba', tile('1*4 2*4 | 1*8', 16), -29, -12, { pan: 0.1, send: 0.3 }),
        drum({ ...big, ...frame }, 'G..BG.B. | G..BG.BB', 16, -26, { send: 0.25 }),
      ],
    },
  }

}

/** Sieg: Das Sindbad-Motiv kommt in Dur nach Hause, die ganze Kapelle tanzt. */
function victory(): Piece {
  const key = { tonic: 62, scale: scales.dur, units: 12 }
  const { play, hold, figure } = band(key)
  const a = `1*2 1 5*3 6*2 5 5*3 | 4*2 3 4*2 5 3*6 | 1'*3 7*2 6 5*3 3*3 | 4*2 3 2*2 1 2*6 |
             1*2 1 5*3 6*2 5 5*3 | 4*2 5 6*2 7 1'*6 | 6*2 5 4*2 3 2*2 3 7,*3 | 1*9 _*3`
  const b = `3'*3 2'*2 1' 7*3 5*3 | 6*2 7 1'*2 6 5*6 | 4*2 5 6*2 4 3*2 4 5*3 | 2*2 3 4*2 3 2*6 |
             3'*3 2'*2 1' 7*3 5*3 | 6*2 7 1'*2 2' 3'*6 | 2'*2 1' 7*2 6 5*2 4 2*3 | 1*6 5*3 5*3`
  const prog = join(`1 3 5 | 4, 6, 1 | 6, 1 3 | 5, 7, 2 | 1 3 5 | 4, 6, 1 | 5, 7, 2 | 1 3 5`,
    `5, 7, 2 | 4, 6, 1 | 4, 6, 1 | 5, 7, 2 | 5, 7, 2 | 4, 6, 1 | 5, 7, 2 | 1 3 5`)
  return {
    id: 'victory', title: 'Sieg in Basra', bars: 16, key, space: 'hof',
    stems: {
      base: [
        figure('cithara', prog, "a*2 c b*2 c a'*2 c b*2 c", -26, 0, { pan: -0.35, send: 0.25 }),
        figure('bassPizz', prog, 'a*3 a*3 c,*3 a*3', -25, -24, { send: 0.12 }),
        hold('violas', prog, -29, 0, { pan: 0.2, send: 0.4 }),
        hold('choir', prog, -29, -24, { pan: 0, send: 0.55 }),
      ],
      melody: [
        play('erhu', join(a, b), -21, 0, { pan: 0.12, send: 0.28 }),
        play('oud', join(a, b), -23, -12, { pan: -0.15, send: 0.22 }),
        play('qanun', join(a, b), -26, 12, { pan: -0.35, send: 0.3 }),
        play('recorder', b, -24, 0, { pan: 0.35, send: 0.32, from: 8 }),
      ],
      drums: [
        drum(darbuka, 'D.tT.tD.DT.t | D.tT.tD.DTkt', 16, -26, { pan: 0.1, send: 0.18 }),
        drum(small, 'J..j..J..j.j', 16, -35, { pan: 0.4, send: 0.2 }),
        drum(small, '...c.....c..', 16, -34, { pan: -0.3, send: 0.28 }),
        drum(small, 'z.....z.....', 16, -39, { pan: -0.45, send: 0.35 }),
      ],
      danger: [
        play('horn', tile('1*6 5*6 | 6*6 5*6 | 4*6 3*6 | 2*12', 16), -25, -12, { pan: 0.3, send: 0.5 }),
        hold('violins', tile("1 5 | 1 6 | 1 4 | 2 5", 16), -28, 12, { pan: -0.25, send: 0.45 }),
        drum({ ...big, ...frame }, 'G.....G..B.B', 16, -25, { send: 0.35 }),
      ],
    },
  }
}

export const scenes = [title, peril, gamble, victory]

/** Kurze Einwürfe, die über jedes laufende Thema passen: alle kreisen um D und A. */
export function stings(): Sting[] {
  const minor = { tonic: 62, scale: scales.moll, units: 12 }
  const major = { tonic: 62, scale: scales.dur, units: 12 }
  const m = band(minor), M = band(major), h = band({ ...minor, scale: scales.hijaz })
  return [
    { id: 'danger', title: 'Gefahr', bars: 2, space: 'hoehle', tracks: [
      drum(big, 'G.g...G..... | ............', 1, -20, { send: 0.3 }),
      m.play('celloTrem', '1+b2*12 | 1+b2*3 _*9', -23, -12, { pan: 0.2, send: 0.4 }),
      m.play('celloSpic', '1! 1 1 1! 1 1 b2! 1 1 1! _*2', -21, -24, { pan: -0.2, send: 0.3 }),
      m.play('horn', '_*3 5*3 b6*6 | 5*4 _*8', -24, -12, { pan: 0.3, send: 0.45 }),
    ] },
    { id: 'escaped', title: 'Entkommen', bars: 2, space: 'see', tracks: [
      M.play('recorder', '_*2 5 6*2 5 3*2 2 1*3 | 1*6 _*6', -21, 12, { send: 0.4 }),
      M.play('harp', "5' 3' 1' 5 3 1 5, 3 5 1' _*2 | 1+5+3'*6 _*6", -21, 0, { pan: 0.25, send: 0.4 }),
    ] },
    { id: 'trophy', title: 'Ungeheuer besiegt', bars: 3, space: 'hof', tracks: [
      M.play('erhu', "1 1 1 5*3 6 6 5 5*3 | 1'*12 | _*12", -20, 0, { pan: 0.12, send: 0.35 }),
      M.play('horn', "1 1 1 5*3 6 6 5 5*3 | 1+5+1'*12 | _*12", -20, -12, { pan: -0.2, send: 0.4 }),
      M.play('qanun', "_*12 | 1' 3' 5' 1'' 5' 3' 1'*6 | _*12", -24, 0, { pan: -0.35, send: 0.4 }),
      drum({ ...big, ...frame }, 'B.BG..B.BG.. | G...........', 2, -22, { send: 0.3 }),
      drum(small, '............ | z...........', 2, -34, { send: 0.4 }),
    ] },
    { id: 'treasure', title: 'Schatz', bars: 2, space: 'hof', tracks: [
      h.play('qanun', "1 3 5 1' 3' 5' 1''*6 | _*12", -20, 12, { pan: -0.2, send: 0.4 }),
      h.play('glocken', "_*3 1 3 5 1'*6 | _*12", -28, 24, { pan: 0.3, send: 0.45 }),
      h.play('harp', '1+5*12 | _*12', -24, -12, { send: 0.35 }),
      drum(small, 'w...........', 1, -32, { pan: 0.3, send: 0.3 }),
    ] },
    { id: 'loss', title: 'Verlust', bars: 2, space: 'hof', tracks: [
      h.play('bassoon', '5*2 4 3*2 2 1*6 | _*12', -20, -12, { pan: -0.1, send: 0.3 }),
      h.play('celloPizz', '5*2 4 3*2 2 1*6 | _*12', -22, -12, { pan: 0.15, send: 0.3 }),
      h.play('erhu', '_*6 2/*3 1*3 | _*12', -26, 0, { pan: 0.25, send: 0.35 }),
    ] },
    { id: 'death', title: 'Tod', bars: 4, space: 'nebel', tracks: [
      drum(big, 'Q...', 1, -23, { send: 0.2 }),
      m.play('ney', "_*3 1*3 5*6 | 6*2 5 4*2 3 1*6 | _*12 | _*12", -20, 0, { send: 0.5 }),
      m.play('cellos', '1+5*12 | 6,+3*6 1+5*6 | 1*6 _*6 | _*12', -23, -12, { pan: -0.15, send: 0.45 }),
      m.play('choir', '1+5*12 | 6,+3*6 1+5*6 | 1*6 _*6 | _*12', -24, -24, { pan: 0.15, send: 0.6 }),
      m.play('bass', '1*12 | 6,*6 1*6 | 1*6 _*6 | _*12', -26, -24, { send: 0.3 }),
    ] },
    { id: 'turn', title: 'Du bist am Zug', bars: 1, space: 'hof', tracks: [
      m.play('qanun', "1 5 1'*4 _*6", -22, 12, { pan: -0.1, send: 0.35 }),
      m.play('cithara', "1 5 1'*4 _*6", -24, 0, { pan: 0.2, send: 0.3 }),
    ] },
    { id: 'story', title: 'Erzählung', bars: 2, space: 'nebel', tracks: [
      m.play('ney', "5/*2 4 5*3 7*2 5 4 5*2 | _*12", -20, 0, { send: 0.5 }),
      m.play('harp', "1 5 1' 3' 5' _ 4 1' 2' _*3 | 1+5+1'*6 _*6", -23, -12, { pan: 0.25, send: 0.45 }),
    ] },
  ]
}
