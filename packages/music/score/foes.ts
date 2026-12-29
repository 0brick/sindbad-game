import { scales } from '../render/notation.ts'
import { band, big, darbuka, drum, frame, join, small, tile, type Piece } from './piece.ts'

/** Große Spinne: acht Beine, acht Töne, dazu ein Fünfertakt, der nie ganz aufgeht. */
function spider(): Piece {
  const key = { tonic: 62, scale: scales.lokrisch, units: 10 }
  const { play, hold } = band(key)
  const a = `1. 2. 1. 5. 4. _ 3. 2. 3. 1. | 1. 2. 1. 5. 6. _ 5. 4. 5. _ | 1. 2. 1. 5. 4. _ 3. 2. 3. 1. | 2.*3 7,.*2 1.*5 |
             5. 6. 5. 2'. 1'. _ 7. 6. 7. 5. | 5. 6. 5. 2'. 3'. _ 2'. 1'. 2'. _ | 6. 5. 4. 3. 5. 4. 3. 2. 4. 3. | 2.*3 7,.*2 1.*5`
  const creep = `5/*5 4*5 | 3*3 4*2 2*5 | 5/*5 6*5 | 7*3 6*2 5*5 | 1'/*5 7*5 | 6*3 5*2 4*5 | 3*3 4*2 3*3 2*2 | 1*5 _*5`
  return {
    id: 'spider', title: 'Große Spinne', bars: 16, key, space: 'hoehle',
    stems: {
      base: [
        play('celloPizz', tile('1*3 5,*2 1*3 2*2 | 1*3 5,*2 1*3 7,*2', 16), -25, -12, { pan: -0.2, send: 0.35 }),
        hold('violinTrem', tile('1 | 2 | 1 | 7,', 16), -34, 12, { pan: 0.3, send: 0.55 }),
        play('glass', tile("_*10 | 5*10", 16), -38, 12, { pan: -0.4, send: 0.6 }),
      ],
      melody: [
        play('violinPizz', a, -21.5, 0, { pan: -0.12, send: 0.3 }),
        play('violinSpic', a, -26, 0, { pan: 0.25, send: 0.3 }),
        play('erhu', creep, -21, 0, { pan: 0.05, send: 0.45, from: 8 }),
        play('violinPizz', tile('1. 2. 1. 5. 4. _ 3. 2. 3. 1.', 8), -27, 0, { pan: -0.3, send: 0.35, from: 8 }),
      ],
      drums: [
        drum(small, 'C.C.CC.C.C | C.CC.C.CC.', 16, -33, { pan: 0.3, send: 0.35 }),
        drum(frame, 'b.....h... | b..h..h.h.', 16, -28, { pan: -0.1, send: 0.35 }),
        drum(small, 'xxxxxxxxxxxxxxxxxxxx', 16, -40, { pan: -0.45, send: 0.2 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 2 1 1 5, 1 1 2 3 | 1 1 2 1 1 5 4 3 2 7,', 16), -22.5, -24, { pan: -0.2, send: 0.3 }),
        hold('violas', tile('1 2 | 1 2 | 5, 2 | 1 b2', 16), -31, 0, { pan: 0.25, send: 0.45 }),
        play('horn', tile('_*5 5/*5 | 4*10 | _*5 3/*5 | 2*10', 16), -27.5, -12, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..B..G.B. | G..B..GBBB', 16, -24.5, { send: 0.3 }),
      ],
    },
  }
}

/** Einäugiger Riese: stapft auf Tuba und Fagott. Das Motiv starrt auf einen einzigen Ton. */
function giant(): Piece {
  const key = { tonic: 43, scale: scales.phrygisch, units: 8 }
  const { play, hold } = band(key)
  const a = `1*2 1. 1. 2*2 1*2 | 1*2 1. 1. 3*2 2*2 | 1*2 1. 1. 4*2 3*2 | 2*3 7, 1*4 |
             5*2 5. 5. 6*2 5*2 | 5*2 4 3 4*2 3*2 | 2*2 3 2 1*2 7,*2 | 1*4 _*4`
  const b = `1'*3 7 6*2 5*2 | 6*3 5 4*4 | 5*3 4 3*2 2*2 | 3*3 2 1*4 |
             1. 1. 2. 2. 3. 3. 4. 4. | 5*4 b5*4 | 4*2 3*2 2*2 7,*2 | 1*6 _*2`
  return {
    id: 'giant', title: 'Einäugiger Riese', bars: 16, key, space: 'hoehle',
    stems: {
      base: [
        play('bassPizz', tile('1*4 5,*4 | 1*4 2*4', 16), -24, 0, { pan: 0, send: 0.2 }),
        hold('cellos', tile("1 5 | 1 5 | 1 5 | 2 b6", 16), -29, 0, { pan: -0.2, send: 0.4 }),
        hold('choir', tile('1 5 | 1 5 | 1 5 | 2 6', 16), -31, 0, { pan: 0.15, send: 0.55 }),
        play('violinPizz', tile('_*2 1+5 _ _*2 1+5 _ | _*2 1+5 _ _*2 2+6 _', 16), -28, 24, { pan: 0.3, send: 0.35, high: 4 }),
      ],
      melody: [
        play('tuba', join(a, b), -21.5, 0, { pan: 0.05, send: 0.28, high: 5 }),
        play('bassoon', join(a, b), -21, 12, { pan: -0.15, send: 0.3, high: 5 }),
        play('clarinet', b, -26, 24, { pan: 0.3, send: 0.35, from: 8 }),
      ],
      drums: [
        drum(big, 'G...G... | G...G..g', 16, -25, { pan: 0, send: 0.35 }),
        drum(frame, '..h...h. | ..h...hh', 16, -30, { pan: 0.25, send: 0.35, high: 4 }),
        // Klirrende Kette bei jedem Schritt
        drum(small, 'J.j.J.j. | J.j.J.jj', 16, -34, { pan: -0.35, send: 0.4 }),
      ],
      danger: [
        play('celloSpic', tile("1 1 1 2 1 1 3 2 | 1 1 1 2 4 3 2 7,", 16), -22.5, 0, { pan: -0.2, send: 0.3 }),
        hold('celloTrem', tile('1 2 | 1 2 | 1 b5 | 1 2', 16), -29, 12, { pan: 0.25, send: 0.45 }),
        play('horn', tile("5*4 6*4 | 5*8 | 3*4 4*4 | 2*8", 16), -27, 12, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G.BBG.B. | G.BBG.BB', 16, -24.5, { send: 0.3 }),
      ],
    },
  }
}

/** Böser Geist der Lampe: Klarinette windet sich wie Rauch durch Maqam Saba, 9/8 (2+2+2+3). */
function genie(): Piece {
  const key = { tonic: 62, scale: scales.saba, units: 9 }
  const { play, hold } = band(key)
  const a = `1*2 2*2 3*2 4 3 2 | 3/*2 2*2 1*2 1~*3 | 3*2 4*2 5*2 6 5 4 | 4*2 3*2 4*2 3~*3 |
             5*2 6*2 7*2 1' 7 6 | 5*2 4*2 3*2 4*3 | 3 2 3 4 3 2 3 2 1 | 1*6 _*3`
  const b = `1'/*4 7*2 6*3 | 5*4 6 5 4*3 | 7/*4 6*2 5*3 | 4*4 5 4 3*3 |
             6*2 5 4 5*2 4*3 | 5*2 4 3 4*2 3*3 | 4 3 2 3 2 1 2 1 7, | 1*9`
  return {
    id: 'genie', title: 'Böser Geist der Lampe', bars: 16, key, space: 'nebel',
    stems: {
      base: [
        hold('drone', tile('1', 16), -31, -12, { send: 0.4 }),
        play('harp', tile("1 _ 5 _ 1' _ 3' _ 5 | 1 _ 5 _ 1' _ 4' _ 3'", 16), -27, -12, { pan: 0.35, send: 0.5 }),
        hold('choir', tile('1 5 | 1 5 | 1 3 | 1 4', 16), -30, -24, { pan: -0.1, send: 0.65 }),
        play('glocken', tile("_*4 5 _ 4 _ 3 | _*9 | _*4 4 _ 3 _ 1 | _*9", 16), -37, 24, { pan: -0.45, send: 0.6 }),
      ],
      melody: [
        play('clarinet', join(a, b), -20.5, 0, { pan: 0.05, send: 0.4 }),
        play('psaltery', b, -28, 12, { pan: -0.35, send: 0.55, from: 8 }),
      ],
      drums: [
        drum(darbuka, 'D.T.D.T.t | D.T.DkTkt', 16, -28, { pan: 0.12, send: 0.35 }),
        drum(small, 'z...z.z.. | ....z.z..', 16, -39, { pan: 0.45, send: 0.45 }),
        drum(small, 'w........ | ......... | ......... | .........', 16, -39, { pan: -0.4, send: 0.5 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 4 4 3 3 1', 16), -23, -24, { pan: -0.2, send: 0.35 }),
        hold('violinTrem', tile('3 4 | 3 4 | 1 4 | 3 4', 16), -29, 0, { pan: 0.3, send: 0.5 }),
        play('horn', tile("_*4 5*2 b5*3 | 4*9 | _*4 4*2 3*3 | b2*9", 16), -27.5, -12, { pan: 0.3, send: 0.55 }),
        drum({ ...big, ...frame }, 'G.B.G.B.B | G.B.G.GBB', 16, -25, { send: 0.35 }),
      ],
    },
  }
}

/** Riesige Seeschlange: Celli gleiten in Wellen auf und ab, nie abrupt, immer unter der Oberfläche. */
function serpent(): Piece {
  const key = { tonic: 52, scale: scales.phrygisch, units: 12 }
  const { play, hold } = band(key)
  const a = `1*3 2*3 1*3 7,*3 | 1*3 3*3 2/*6 | 1*3 2*3 4*3 3*3 | 2*6 1*6 |
             5*3 6*3 5*3 4*3 | 5*3 7*3 6/*6 | 5*3 4*3 3*3 2*3 | 1*12`
  const b = `1'/*6 7*3 6*3 | 7*6 5*6 | 6/*6 5*3 4*3 | 5*6 3*6 |
             4*3 5*3 6*3 4*3 | 3*3 4*3 5*3 3*3 | 2*3 3*3 4*3 2*3 | 1*9 _*3`
  const wave = tile("1 5 1' 3' 1' 5 1 5 1' 3' 1' 5 | 2 6 2' 4' 2' 6 2 6 2' 4' 2' 6 | 1 5 1' 3' 1' 5 1 5 1' 3' 1' 5 | 7, 4 7 2' 7 4 1 5 1' 3' 1' 5", 16)
  return {
    id: 'serpent', title: 'Riesige Seeschlange', bars: 16, key, space: 'see',
    stems: {
      base: [
        play('harp', wave, -26, 0, { pan: 0.35, send: 0.4 }),
        hold('bass', tile('1 | 2 | 1 | 1', 16), -27.5, -12, { pan: 0, send: 0.25 }),
        hold('violas', tile("1 5 | 2 6 | 1 5 | 7, 5", 16), -31, 12, { pan: -0.25, send: 0.45 }),
        drum(small, 'o... | .... | .... | ....', 16, -34, { send: 0.4 }),
      ],
      melody: [
        play('cellos', join(a, b), -20, 0, { pan: -0.08, send: 0.35 }),
        play('bassoon', a, -26, 0, { pan: 0.2, send: 0.35 }),
        play('oboe', b, -24, 12, { pan: 0.25, send: 0.4, from: 8 }),
      ],
      drums: [
        drum(frame, 'B.....h..b.. | B..b..h..b.h', 16, -26.5, { pan: 0, send: 0.35 }),
        drum(small, 'x..x..x..x..', 16, -40, { pan: 0.45, send: 0.2 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 2 1 1 2 1 1 3 2 1 7,', 16), -22.5, -12, { pan: 0.2, send: 0.3 }),
        hold('violinTrem', tile("1 2 | 2 3 | 1 b5 | 1 2", 16), -29.5, 12, { pan: 0.3, send: 0.45 }),
        play('horn', tile('5/*6 6*6 | 5*12 | 4/*6 3*6 | 2*12', 16), -27, 0, { pan: -0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G.....G..B.. | G..B..G..B.B', 16, -24.5, { send: 0.35 }),
      ],
    },
  }
}

/** Piraten: frecher Jig auf Dudelsackpfeife und Fidel, 12/8 in dorischem G. */
function pirates(): Piece {
  const key = { tonic: 67, scale: scales.dorisch, units: 12 }
  const { play, hold, figure } = band(key)
  const a = `1 1 1 3*2 1 4 3 1 7,*2 1 | 1 1 1 3*2 4 5*3 5*3 | 6 5 4 5*2 3 4 3 1 3*2 4 | 3*2 2 1*2 7, 1*3 _*3 |
             1 1 1 3*2 1 4 3 1 7,*2 1 | 1 1 1 3*2 5 7*3 6*3 | 5 6 5 4*2 3 4 5 4 3*2 2 | 1*3 1*3 1*3 _*3`
  const b = `1'*3 7*2 6 5*3 5*2 6 | 7*2 6 5*2 4 5*6 | 6*3 5*2 4 3*3 3*2 4 | 5*2 4 3*2 2 1*6 |
             1'*3 7*2 6 5*3 5*2 6 | 7*2 1' 2'*2 7 1'*6 | 6 5 4 5 4 3 4 3 2 3 2 7, | 1*3 5,*3 1*3 _*3`
  const prog = join(`1 5 1' | 1 3 5 | 4, 6, 1 | 7, 2 4 | 1 5 1' | 1 3 5 | 4, 6, 1 | 1 5 1'`,
    `1 5 1' | 7, 2 4 | 4, 6, 1 | 7, 2 4 | 1 5 1' | 7, 2 4 | 4, 6, 1 | 1 5 1'`)
  return {
    id: 'pirates', title: 'Piraten', bars: 16, key, space: 'see',
    stems: {
      base: [
        figure('strumstick', prog, "a+b b c a+b b c a+b b c a+b c b", -26, -12, { pan: 0.35, send: 0.2 }),
        figure('bassPizz', prog, 'a*3 a*3 a*3 c,*3', -24.5, -24, { send: 0.12 }),
        hold('drone', tile('1 5', 16), -32, -12, { pan: -0.1, send: 0.3 }),
      ],
      melody: [
        play('erhu', join(a, b), -20.5, 0, { pan: 0.08, send: 0.25 }),
        play('chanter', join(a, b), -25, 0, { pan: -0.25, send: 0.3 }),
        play('accordion', b, -27, -12, { pan: 0.3, send: 0.25, from: 8 }),
      ],
      drums: [
        drum(frame, 'B.hb.hB.hb.h | B.hb.hB.hbhh', 16, -25.5, { pan: 0, send: 0.2 }),
        drum(small, '...J.....J.. | ...J..j..J.j', 16, -36, { pan: 0.4, send: 0.2 }),
        drum(small, 'x.xx.xx.xx.x', 16, -39, { pan: -0.45, send: 0.1 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 1 7, 1 1 1 3 2 7, | 1 1 1 1 1 7, 4 4 4 3 2 7,', 16), -22.5, -24, { pan: -0.2, send: 0.25 }),
        hold('celloTrem', tile('1 b2 | 1 3 | 1 b2 | 7, 2', 16), -29, -12, { pan: 0.25, send: 0.4 }),
        play('horn', tile('1*3 1*3 3*6 | 4*6 3*6 | 1*3 1*3 b5*6 | 4*12', 16), -27, -12, { pan: 0.3, send: 0.45 }),
        drum({ ...big, ...frame }, 'G..B.BG..B.B | G..B.BG.BB.B', 16, -24.5, { send: 0.3 }),
      ],
    },
  }
}

/** Zweikampf: Oud gegen Fidel. Einer legt vor, der andere überbietet, am Ende gleichzeitig. */
function duel(): Piece {
  const key = { tonic: 62, scale: scales.harmonisch, units: 8 }
  const { play, hold } = band(key)
  const oud = `1 1*.5 2*.5 3 1 5*2 4*2 | _*8 | 5 5*.5 4*.5 3 5 4*2 3*2 | _*8 |
               1' 1'*.5 7*.5 6 5 6*2 5*2 | _*8 | 6 5 4 3 4 3 2 7, | 1*2 5*2 1*2 _*2 |
               1 2 3 4 5*2 1'*2 | _*8 | 1 2 3 4 6*2 5*2 | _*8 |
               3 3*.5 4*.5 5 3 2 2*.5 3*.5 4 2 | 1 1*.5 2*.5 3 1 7, 1 2 7, | 6 5 4 3 2 3 4 2 | 1*2 5,*2 1*2 _*2`
  const fiddle = `_*8 | 6 6*.5 5*.5 4 6 5~*4 | _*8 | 2 3 2 7, 1~*4 |
                  _*8 | 4 4*.5 5*.5 6 4 5~*4 | 6 5 4 3 4 3 2 7, | 1*2 5*2 1*2 _*2 |
                  _*8 | 7 1' 7 6 5~*4 | _*8 | 4 5 4 3 2~*4 |
                  5 5*.5 6*.5 7 5 4 4*.5 5*.5 6 4 | 3 3*.5 4*.5 5 3 2 3 4 2 | 1' 7 6 5 4 5 6 7 | 1'*2 5*2 1'*2 _*2`
  const prog = `1 5 | 4, 1 | 1 5 | 5, 2 | 1 5 | 4, 1 | 5, 2 | 1 5 | 1 5 | 5, 2 | 1 5 | 5, 2 | 1 5 | 1 5 | 4, 1 | 1 5`
  return {
    id: 'duel', title: 'Zweikampf', bars: 16, key, space: 'hof',
    stems: {
      base: [
        play('celloPizz', tile('1 _ 1 5, _ 1 5, _ | 1 _ 1 5, _ 1 7, _', 16), -24.5, -24, { pan: 0, send: 0.2 }),
        hold('violas', prog, -31, -12, { pan: 0.2, send: 0.4 }),
        hold('cellos', prog, -31, -24, { pan: -0.2, send: 0.35 }),
      ],
      melody: [
        play('oud', oud, -20.5, 0, { pan: -0.4, send: 0.2 }),
        play('erhu', fiddle, -20.5, 0, { pan: 0.4, send: 0.25 }),
      ],
      drums: [
        drum(darbuka, 'D.t.T.t.D.D.T.t. | D.t.T.t.D.D.T.kk', 16, -26, { pan: 0.05, send: 0.18 }),
        drum(small, '..c...c. | ..c..cc.', 16, -34, { pan: -0.2, send: 0.3 }),
        drum(small, 'x.x.x.x.x.x.x.x.', 16, -39, { pan: 0.45, send: 0.1 }),
      ],
      danger: [
        play('celloSpic', tile('1*.5 1*.5 1 2 1 1*.5 1*.5 1 3 2 | 1*.5 1*.5 1 2 1 5 4 3 2', 16), -22.5, -24, { pan: -0.15, send: 0.25 }),
        hold('violinTrem', tile("1 5 | 1 6 | 1 5 | 7, 5", 16), -30, 0, { pan: 0.3, send: 0.4 }),
        play('horn', tile('_*4 5*2 6*2 | 5*8 | _*4 3*2 4*2 | 2*8', 16), -27.5, -12, { pan: 0, send: 0.5 }),
        drum({ ...big, ...frame }, 'G.BBG.B. | G.BBGBBB', 16, -24.5, { send: 0.28 }),
      ],
    },
  }
}

export const foes = [spider, giant, genie, serpent, pirates, duel]
