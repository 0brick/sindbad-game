import { scales } from '../render/notation.ts'
import { band, big, darbuka, drum, frame, join, roots, small, tile, type Piece } from './piece.ts'

/** Basra: Heimathafen, stolz und geschäftig. Oud und Qanun über dem Maqsum-Rhythmus. */
function basra(): Piece {
  const key = { tonic: 62, scale: scales.hijaz, units: 8 }
  const { play, hold, figure } = band(key)
  const a = `5*1.5 5*.5 6 5 4 3 4*2 | 5 4 3 2 3~*2 1*2 | 2*1.5 3*.5 4 5 4 3 2 3 | 1*3 7, 1*2 _*2 |
             5*1.5 5*.5 6 5 4 3 4*2 | 5 6 7 1' 7~*2 5*2 | 6*1.5 5*.5 4 3 2 4 3 2 | 1*6 _*2`
  const b = `1'*3 7 1' 2' 1' 7 | 6 7 6 5 6~*2 5*2 | 7*3 6 7 1' 7 6 | 5 6 5 4 5~*2 3*2 |
             4*1.5 5*.5 6 5 4 3 4 2 | 3*1.5 4*.5 5 4 3 2 3 1 | 2 3 4 5 6 5 4 3 | 5*4 5. 5. 5*2`
  const pa = `1 5 1' | 1 5 1' | 2 4 6 | 1 3 5 | 1 5 1' | 1 3 5 | 2 4 6 | 1 5 1'`
  const pb = `4, 1 6 | 4, 1 6 | 7, 2 4 | 1 3 5 | 4, 1 6 | 1 3 5 | 2 4 6 | 1 3 5`
  const prog = join(pa, pb, pa)
  return {
    id: 'basra', title: 'Basra', bars: 24, key, prog, space: 'hof',
    stems: {
      base: [
        figure('cithara', prog, 'a*2 c b c*2 b c | a*2 c b c b a b', -25, 0, { pan: -0.35, send: 0.25 }),
        figure('bassPizz', prog, 'a*3 a a*2 c,*2', -25, -24, { send: 0.12 }),
        hold('violas', prog, -31, -12, { pan: 0.25, send: 0.4 }),
        hold('cellos', tile('1 5', 24), -31, -24, { pan: -0.1, send: 0.35 }),
      ],
      melody: [
        play('oud', join(a, b, a), -20, -12, { pan: -0.08, send: 0.22 }),
        play('qanun', join(b, a), -25, 12, { pan: 0.32, send: 0.3, from: 8 }),
      ],
      drums: [
        drum(darbuka, 'DT.TD.T. | DT.TD.TT | DT.TD.T. | DTkTDkTK', 24, -25, { pan: 0.12, send: 0.16 }),
        drum(small, 'x.x.x.x.x.x.x.x.', 24, -39, { pan: -0.45, send: 0.1 }),
        drum(frame, 'B...b...', 24, -30, { pan: -0.15, send: 0.25 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 2 1 1 3 2 1 | 1 1 2 1 4 3 2 1', 24), -23, -24, { pan: -0.2, send: 0.25 }),
        hold('celloTrem', tile("1 2 | 1 2 | 1 b3 | 1 2", 24), -29, -12, { pan: 0.25, send: 0.4 }),
        play('horn', tile('_*4 5*2 6*2 | 5*8 | _*4 2*2 3*2 | 2*8', 24), -27, -12, { pan: 0.35, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..BG.B. | G..BG.BB', 24, -25, { send: 0.3 }),
      ],
    },
  }
}

/** Nhill, die Stadt des Elfenbeins: warmes Holz, Kalimba und Balafon, schaukelnder 12/8. */
function nhill(): Piece {
  const key = { tonic: 67, scale: scales.pentatonik, units: 12 }
  const { play, hold, figure } = band(key)
  const minor = band({ ...key, scale: scales.moll })
  const a = `1'*3 5 4*2 3*3 4*3 | 2*3 3 2*2 1*6 | 1*2 2 3*3 4*2 5 4*3 | 3*3 2 3*2 4*6 |
             1'*3 5 4*2 3*3 4*3 | 5*3 4 3*2 2*3 3*3 | 2*2 1 5,*3 1*2 2 3*3 | 1*9 _*3`
  const b = `4*2 5 1'*3 2'*2 1' 5*3 | 1'*3 5 4*2 5*6 | 4*2 5 1'*3 3'*2 2' 1'*3 | 2'*3 1' 5*2 1'*6 |
             2'*2 1' 5*3 1'*2 5 4*3 | 5*2 4 3*3 4*2 3 2*3 | 3*3 4 3*2 2*3 5,*3 | 1*9 _*3`
  const pa = `1 3 5 | 6, 1 3 | 1 3 5 | 3 5 7 | 1 3 5 | 3 5 7 | 6, 1 3 | 1 3 5`
  const pb = `3 5 7 | 7, 2 4 | 6, 1 3 | 3 5 7 | 3 5 7 | 7, 2 4 | 4, 6, 1 | 1 3 5`
  const prog = join(pa, pb, pa)
  return {
    id: 'nhill', title: 'Nhill', bars: 24, key, prog, space: 'hof',
    stems: {
      base: [
        play('kalimba', tile("1 _ 4 1' _ 4 2' _ 4 1' _ 5 | 1 _ 3 1' _ 4 2' _ 5 1' _ 4", 24), -26, 0, { pan: 0.3, send: 0.3 }),
        play('marimba', tile('1*2 5, 1*3 3*2 1 5,*3 | 1*2 5, 1*3 4*2 3 1*3', 24), -27, -12, { pan: -0.3, send: 0.2 }),
        minor.figure('bassPizz', prog, 'a*5 a a*3 c,*3', -26, -24, { send: 0.12 }),
        minor.hold('violas', prog, -32, -12, { pan: 0.1, send: 0.45 }),
      ],
      melody: [
        play('recorder', join(a, b, a), -20.5, 0, { pan: 0.05, send: 0.32 }),
        play('balafon', join(b, a), -27, 0, { pan: -0.35, send: 0.25, from: 8 }),
      ],
      drums: [
        drum(frame, 'B..h.hb.hh.. | B..h.hb.hH.h', 24, -26, { pan: -0.1, send: 0.22 }),
        drum(small, 'x.xx.xx.xx.x', 24, -39, { pan: 0.45, send: 0.1 }),
        drum(darbuka, '...t.....t.k', 24, -34, { pan: 0.25, send: 0.2 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 3 1 1 2 1 1 5, 1 1', 24), -23, -24, { pan: -0.2, send: 0.25 }),
        minor.hold('violinTrem', tile("1 5 | 1 b6 | 1 5 | b2 5", 24), -30, 0, { pan: 0.3, send: 0.4 }),
        minor.play('horn', tile('_*6 5*3 6*3 | 5*12 | _*6 3*3 4*3 | b2*12', 24), -28, -24, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..B..G..B.B', 24, -25, { send: 0.3 }),
      ],
    },
  }
}

/** Ayr, die Stadt der Ambra: Räucherduft und Traum. Ney im Maqam Bayati mit echten Vierteltönen, 9/8. */
function ayr(): Piece {
  const key = { tonic: 57, scale: scales.bayati, units: 9 }
  const { play, hold, figure } = band(key)
  const a = `5*6 4 5 4 | 3*3 2~*3 1*3 | 2 3 4 3*3 2~*3 | 1*9 |
             5*3 6/*2 5 4*3 | 5*2 4 3*6 | 4*2 3 2~*3 3 2 7, | 1*9`
  const b = `1'/*6 7 6 5 | 7*3 6*2 5 6*3 | 5*3 4 5 6 5*3 | 4~*9 |
             4*3 5*2 4 3*3 | 3*3 4*2 3 2*3 | 3 2 1 7,*3 2*3 | 1*9`
  const pa = `1 3 5 | 6, 1 3 | 1 5 1' | 1 3 5 | 1 5 1' | 3 5 7 | 1 5 1' | 1 3 5`
  const pb = `4, 6, 1 | 6, 1 3 | 1 5 1' | 4, 6, 1 | 1 5 1' | 6, 1 3 | 1 5 1' | 1 3 5`
  const prog = join(pa, pb, pa)
  return {
    id: 'ayr', title: 'Ayr', bars: 24, key, prog, space: 'nebel',
    stems: {
      base: [
        figure('harp', prog, "a c a' b' c' b' a' c b", -26, 0, { pan: -0.3, send: 0.4 }),
        hold('drone', tile('1', 24), -33, -12, { send: 0.3 }),
        hold('choir', prog, -30, -12, { pan: 0.1, send: 0.6 }),
        hold('cellos', tile('1 5', 24), -32, -12, { pan: 0.2, send: 0.4 }),
      ],
      melody: [
        play('ney', join(a, b, a), -20.5, 0, { pan: 0.08, send: 0.45 }),
        play('psaltery', a, -28, 12, { pan: -0.35, send: 0.5, from: 16 }),
      ],
      drums: [
        drum(frame, 'B..h..b.h | B..h..bhh', 24, -28, { pan: 0.1, send: 0.35 }),
        drum(small, 'z........ | ......z..', 24, -40, { pan: 0.5, send: 0.4 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 3 1 1 2 1 1 7,', 24), -24, -12, { pan: -0.2, send: 0.35 }),
        hold('celloTrem', tile('1 5 | 1 b5', 24), -29, 0, { pan: 0.25, send: 0.5 }),
        hold('organ', tile("1 b2 | 1 b2 | 1 3 | 1 b2", 24), -32, -12, { pan: -0.1, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..B..G.B', 24, -25, { send: 0.35 }),
      ],
    },
  }
}

/** Souan, die Stadt der Diamanten: funkelnder Santur im 10/8 des Samai (3+2+2+3). */
function souan(): Piece {
  const key = { tonic: 69, scale: scales.harmonisch, units: 10 }
  const { play, hold, figure } = band(key)
  const a = `1' 7 1' 5*2 6 5 4 3 4 | 5*3 4 3 2 3 1*3 | 3 2 3 4*2 5 4 3 2 3 | 2*5 7, 1 2*3 |
             1' 7 1' 5*2 6 5 4 3 4 | 5*3 6 7 1' 2' 1'*3 | 6 5 4 3*2 2 1 7, 1 2 | 1*7 _*3`
  const b = `3'*3 2' 1' 7 1' 2'*3 | 1'*3 7 6 5 6 7*3 | 6*3 5 4 3 4 5*3 | 4 3 2 3*2 4 3 2*3 |
             3'*3 2' 1' 7 1' 2'*3 | 1' 2' 3' 2'*2 1' 7 1'*3 | 6 5 6 4*2 5 4 3 2 1 | 7, 1 2 3 2 1 7, 5*3`
  const pa = `1 3 5 | 1 3 5 | 4, 6, 1 | 5, 7, 2 | 1 3 5 | 1 3 5 | 4, 6, 1 | 1 3 5`
  const pb = `1 3 5 | 5, 7, 2 | 4, 6, 1 | 5, 7, 2 | 1 3 5 | 1 3 5 | 4, 6, 1 | 5, 7, 2`
  const prog = join(pa, pb, pa)
  return {
    id: 'souan', title: 'Souan', bars: 24, key, prog, space: 'hof',
    stems: {
      base: [
        figure('harp', prog, "a c a' c b' a' c b' c b", -27, -12, { pan: 0.35, send: 0.35 }),
        figure('chimes', prog, "a'*3 _*4 c'*3 | _*5 b'*5", -34, 0, { pan: -0.45, send: 0.55 }),
        figure('celloPizz', prog, 'a*3 a*2 c,*2 a*3', -26, -24, { send: 0.2 }),
        hold('violins', prog, -33, 0, { pan: -0.15, send: 0.5 }),
        hold('cellos', roots(prog), -32, -24, { pan: 0.1, send: 0.35 }),
      ],
      melody: [
        play('santur', join(a, b, a), -20.5, 0, { pan: -0.05, send: 0.32 }),
        play('oboe', join(b, a), -26, 0, { pan: 0.25, send: 0.35, from: 8 }),
      ],
      drums: [
        drum(darbuka, 'D..T.DDT.. | D.kT.DDTkt', 24, -27, { pan: 0.1, send: 0.22 }),
        drum(small, 'z..z...z.. | z..z.z.z..', 24, -38, { pan: 0.45, send: 0.35 }),
        drum(small, 'j..j.jjj.j', 24, -39, { pan: -0.4, send: 0.2 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 2 1 1 3 1 2 1 7,', 24), -23, -24, { pan: -0.2, send: 0.3 }),
        hold('violinTrem', tile("1 2 | 1 2 | 1 4 | 7, 2", 24), -30, 0, { pan: 0.3, send: 0.45 }),
        play('horn', tile('_*5 5*2 6*3 | 5*10 | _*5 2*2 3*3 | 2*10', 24), -28, -24, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..B.GGB.B', 24, -25, { send: 0.3 }),
      ],
    },
  }
}

/** Bur, der teure Zwischenhafen: Fagott und Klarinette feilschen im schnellen 7/8 (3+2+2). */
function bur(): Piece {
  const key = { tonic: 62, scale: scales.nikriz, units: 14 }
  const { play, hold, figure } = band(key)
  const a = `1 2 3 4*2 3 4 5*3 4*2 3*2 | 4 3 2 3*2 2 1 2*3 1*4 | 1 2 3 4*2 3 4 5*3 6*2 5*2 | 4*3 3 4 5 4 5*7 |
             1' 7 6 5*2 6 7 1'*3 7*2 6*2 | 7 6 5 4*2 5 6 5*3 4*2 3*2 | 4 3 2 3*2 2 1 2*3 7,*2 2*2 | 1*3 5*2 5*2 1*3 _*4`
  const ask = `5. 5. 5. 6*2 5*2 4 3 4 5*4 | _*14 | 5. 5. 5. 6*2 5*2 4 3 2 3*4 | _*14 |
               5. 5. 5. 6*2 5*2 4 3 4 5*4 | _*14 | 5 4 3 4*2 5 4 3*3 2*4 | 1*3 2*2 3*2 4*3 5*4`
  const reply = `_*14 | 7. 7. 7. 1'*2 7*2 6 5 4 5*4 | _*14 | 4 3 2 1*2 2*2 3*3 2*4 |
                 _*14 | 1'. 1'. 1'. 2'*2 1'*2 7 6 5 6*4 | 5 4 3 4*2 5 4 3*3 2*4 | 1*3 2*2 3*2 4*3 5*4`
  const pa = `1 5 1' | 1 3 5 | 1 5 1' | 5, 7, 2 | 1 3 5 | 5, 7, 2 | 5, 7, 2 | 1 5 1'`
  const pb = `5, 7, 2 | 5, 7, 2 | 1 3 5 | 1 3 5 | 5, 7, 2 | 6, 1 3 | 5, 7, 2 | 5, 7, 2`
  const prog = join(pa, pb, pa)
  return {
    id: 'bur', title: 'Bur', bars: 24, key, prog, space: 'basar',
    stems: {
      base: [
        figure('violinPizz', prog, "_ b+c _ b+c _ b+c _ _ b+c _ b+c _ b+c _", -27, 0, { pan: 0.35, send: 0.2 }),
        figure('bassPizz', prog, 'a*3 c,*2 c,*2 a*3 c,*2 a*2', -24.5, -24, { send: 0.12 }),
        figure('strumstick', prog, 'a c b a c b c a c b a c b c', -29, 0, { pan: -0.4, send: 0.2 }),
      ],
      melody: [
        play('clarinet', a, -21, 0, { pan: 0.15, send: 0.22 }),
        play('bassoon', ask, -21, -12, { pan: -0.25, send: 0.22, from: 8 }),
        play('clarinet', reply, -22, 0, { pan: 0.25, send: 0.22, from: 8 }),
        play('clarinet', a, -21.5, 0, { pan: 0.18, send: 0.22, from: 16 }),
        play('bassoon', a, -25, -12, { pan: -0.25, send: 0.22, from: 16 }),
      ],
      drums: [
        drum(darbuka, 'D.kT.T.D.kT.Tk | D.kT.T.DDkT.Tk', 24, -26, { pan: 0.08, send: 0.14 }),
        drum(small, 'J..j.j.J..j.j.', 24, -36, { pan: -0.4, send: 0.15 }),
        drum(small, '...c.c....c.c.', 24, -36, { pan: 0.4, send: 0.25 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 2 1 3 1 1 1 1 4 3 2 1', 24), -23, -24, { pan: -0.2, send: 0.2 }),
        hold('celloTrem', tile("1 b2 | 1 b2 | 1 4 | 1 b2", 24), -29, -12, { pan: 0.25, send: 0.35 }),
        play('bassoon', tile('_*7 4*3 5*4 | b2*14 | _*7 4*3 3*4 | b2*14', 24), -28, -12, { pan: 0.3, send: 0.35 }),
        drum({ ...big, ...frame }, 'G..B.B.G..B.BB', 24, -25, { send: 0.25 }),
      ],
    },
  }
}

/** Höhle der Diebe: auf Zehenspitzen durchs Gold. Fagott und gezupfte Streicher. */
function thievesCave(): Piece {
  const key = { tonic: 55, scale: scales.hijazkar, units: 8 }
  const { play, hold } = band(key)
  const a = `1. _ 1. 2. 3. _ 2. _ | 1. 7,. 1. 2. 1*2 _*2 | 1. _ 1. 2. 3. 4. 5. _ | 6. 5. 4. 3. 5*2 _*2 |
             5. _ 5. 6. 5. _ 4. _ | 3. 4. 3. 2. 3*2 _*2 | 2. 3. 2. 1. 7,. 1. 2. 7,. | 1. _ 5,. _ 1*2 _*2`
  const b = `1'. _ 7. _ 1'. 7. 6. 5. | 6. _ 5. _ 6*2 _*2 | 5. _ 4. _ 5. 4. 3. 2. | 3. _ 2. _ 3*2 _*2 |
             1. 2. 3. 4. 5. 6. 7. 1'. | 2'*2 1'. 7. 1'*2 _*2 | 6. 5. 4. 3. 2. 3. 2. 7,. | 1*2 _*2 1'!. _ _*2`
  const bassline = tile('1 _*2 5,. 1 _ 5,. _ | 1 _*2 5,. 1 _ 2 7,', 16)
  return {
    id: 'thieves-cave', title: 'Höhle der Diebe', bars: 16, key, space: 'hoehle',
    stems: {
      base: [
        play('celloPizz', bassline, -24.5, -12, { pan: -0.15, send: 0.3 }),
        play('violinPizz', tile('_ _ 1+3 _ _ _ 1+3 _ | _ _ 1+3 _ _ 2+4 _ _', 16), -28, 12, { pan: 0.35, send: 0.35 }),
        hold('cellos', tile('1 5', 16), -36, -12, { send: 0.5 }),
        drum(small, 'n....... | ........ | .....n.. | ........', 16, -38, { pan: 0.5, send: 0.6 }),
      ],
      melody: [
        play('bassoonShort', join(a, b), -21.5, 0, { pan: 0, send: 0.28 }),
        play('violinPizz', join(a, b), -26, 12, { pan: -0.3, send: 0.35 }),
        play('glocken', b, -34, 24, { pan: 0.4, send: 0.5, from: 8 }),
      ],
      drums: [
        drum(frame, 'b..h..h. | b..h.hh.', 16, -29, { pan: 0.1, send: 0.4 }),
        drum(small, '..x...x.', 16, -39, { pan: -0.4, send: 0.3 }),
        drum(small, '........ | ......CC', 16, -38, { pan: 0.35, send: 0.4 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 2 1 1 7, 7, | 1 1 1 2 3 3 2 2', 16), -23, -12, { pan: -0.2, send: 0.3 }),
        hold('violinTrem', tile("1 2 | 1 2 | 7, 2 | 1 2", 16), -30, 12, { pan: 0.3, send: 0.5 }),
        play('tuba', tile('1*4 2*4 | 1*8', 16), -28, -24, { pan: 0.1, send: 0.35 }),
        drum({ ...big, ...frame }, 'G..BG..B | G..BGB.B', 16, -26, { send: 0.35 }),
      ],
    },
  }
}

/** Höhle der Piraten: angetrunkener Walzer, zwei Dreivierteltakte je Takt. Akkordeon. */
function piratesCave(): Piece {
  const key = { tonic: 57, scale: scales.moll, units: 12 }
  const { play, hold, figure } = band(key)
  const a = `1*2 3*2 5*2 6*4 5*2 | 4*2 5 4 3*2 2*6 | 2*2 4*2 6*2 7*4 6*2 | 5*2 6 5 4*2 3*6 |
             1*2 3*2 5*2 1'*4 7*2 | 6*2 7 6 5*2 4*6 | 3*2 4 3 2*2 #7,*2 1*2 2*2 | 1*8 _*4`
  const b = `3'*4 2'*2 1'*2 7*2 1'*2 | 2'*4 7*2 5*6 | 2'*4 1'*2 7*2 6*2 7*2 | 1'*4 5*2 3*6 |
             6*4 7*2 1'*2 7*2 6*2 | 5*4 4*2 3*6 | 4*2 3*2 2*2 3*2 2*2 #7,*2 | 1*8 5,*2 #7,*2`
  const prog = join(`1 3 5 | 5, #7, 2 | 7, 2 4 | 3 5 7 | 1 3 5 | 4, 6, 1 | 5, #7, 2 | 1 3 5`,
    `3 5 7 | 5, 7, 2 | 7, 2 4 | 1 3 5 | 6, 1 3 | 3 5 7 | 5, #7, 2 | 1 3 5`)
  return {
    id: 'pirates-cave', title: 'Höhle der Piraten', bars: 16, key, prog, space: 'taverne',
    stems: {
      base: [
        figure('bassPizz', prog, 'a*2 _*4 c,*2 _*4', -24, -12, { pan: -0.1, send: 0.15 }),
        figure('strumstick', prog, '_*2 b+c*2 b+c*2 _*2 b+c*2 b+c*2', -26, 12, { pan: 0.35, send: 0.2 }),
        hold('drone', tile('1', 16), -36, -12, { send: 0.3 }),
        hold('cellos', prog, -33, 0, { pan: -0.3, send: 0.35 }),
      ],
      melody: [
        play('accordion', join(a, b), -20.5, 0, { pan: 0.05, send: 0.25 }),
        play('erhu', b, -26, 12, { pan: -0.3, send: 0.3, from: 8 }),
      ],
      drums: [
        drum(frame, 'B...h.b...h. | B...h.b.h.h.', 16, -27, { pan: 0, send: 0.2 }),
        drum(small, '..J...J..j.. | ..J.J...J.J.', 16, -36, { pan: 0.4, send: 0.2 }),
        drum(small, '..c.c...c.c.', 16, -36, { pan: -0.4, send: 0.3 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 2 1 1 1 1 #7, 1 1', 16), -23, -12, { pan: -0.2, send: 0.25 }),
        hold('celloTrem', tile('1 b2 | 1 3 | 1 b2 | #7, 2', 16), -29, 0, { pan: 0.25, send: 0.4 }),
        play('tuba', tile('1*6 b2*6 | 1*12', 16), -28, -24, { pan: 0.1, send: 0.3 }),
        drum({ ...big, ...frame }, 'G..B..G..B.B', 16, -25, { send: 0.3 }),
      ],
    },
  }
}

/** Bekannte Welt: Sonne, Rückenwind, Seemannslied. Fidel und Akkordeon in mixolydischem G. */
function knownSea(): Piece {
  const key = { tonic: 67, scale: scales.mixolydisch, units: 12 }
  const { play, hold, figure } = band(key)
  const a = `1*2 1 3*2 5 5*3 6*2 5 | 4*2 3 2*2 3 1*6 | 1*2 1 3*2 5 6*3 1'*2 6 | 5*9 5*2 6 |
             7*2 6 5*2 4 5*3 3*2 1 | 4*2 5 6*2 5 4*3 1*3 | 2*2 3 4*2 3 2*2 1 7,*3 | 1*9 _*3`
  const b = `1'*3 7*2 6 5*3 3*3 | 6*2 5 6*2 7 5*6 | 1'*3 7*2 6 5*2 6 5*2 3 | 4*2 3 4*2 6 5*6 |
             6*3 1'*2 6 5*3 3*3 | 4*2 5 4*2 3 2*6 | 3*2 4 5*2 6 7*2 6 5*2 4 | 5*6 2*3 5*3`
  const pa = `1 3 5 | 4, 6, 1 | 6, 1 3 | 5, 7, 2 | 7, 2 4 | 4, 6, 1 | 7, 2 4 | 1 3 5`
  const pb = `1 3 5 | 4, 6, 1 | 1 3 5 | 4, 6, 1 | 1 3 5 | 2 4 6 | 5, 7, 2 | 5, 7, 2`
  const prog = join(pa, pb, pa)
  return {
    id: 'known-sea', title: 'Bekannte Welt', bars: 24, key, prog, space: 'see',
    stems: {
      base: [
        figure('strumstick', prog, "a*2 c b*2 c a'*2 c b*2 c", -26, -12, { pan: -0.35, send: 0.22 }),
        figure('harp', prog, "_*3 c*2 a' _*3 b'*2 c", -30, -12, { pan: 0.4, send: 0.35 }),
        figure('bassPizz', prog, 'a*5 a c,*3 a*3', -25.5, -24, { send: 0.12 }),
        hold('violas', prog, -32, -12, { pan: 0.2, send: 0.45 }),
        drum(small, 'o... | .... | .... | ....', 24, -37, { send: 0.3 }),
      ],
      melody: [
        play('erhu', join(a, b), -20.5, 0, { pan: 0.05, send: 0.28 }),
        play('accordion', a, -21, -12, { pan: -0.12, send: 0.25, from: 16 }),
        play('erhu', a, -24, 0, { pan: 0.2, send: 0.3, from: 16 }),
      ],
      drums: [
        drum(frame, 'B..h.hb..h.. | B..h.hb..h.h', 24, -27, { pan: -0.05, send: 0.22 }),
        drum(small, 'x.xx.xx.xx.x', 24, -39, { pan: 0.45, send: 0.1 }),
        drum(small, '...J.....J.j', 24, -37, { pan: -0.4, send: 0.2 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 1 1 7, 7, 1 1 1 b3 2 1', 24), -23, -24, { pan: -0.2, send: 0.25 }),
        hold('violinTrem', tile("1 b3 | 1 b3 | 1 4 | b2 4", 24), -30, 0, { pan: 0.3, send: 0.45 }),
        play('horn', tile('_*6 5*3 b6*3 | 5*12 | _*6 b3*3 4*3 | b2*12', 24), -27.5, -24, { pan: 0.3, send: 0.5 }),
        drum({ ...big, ...frame }, 'G..B.BG..B.B', 24, -25, { send: 0.3 }),
      ],
    },
  }
}

/** Unerforschte Welt: Weite, Nebel, Staunen. Flöte über Harfe, Glas und Chor in dorischem E. */
function unknownSea(): Piece {
  const key = { tonic: 64, scale: scales.dorisch, units: 8 }
  const { play, hold, figure } = band(key)
  const a = `1*3 5 4*4 | 3*2 4 3 2*4 | 1*3 5 6*4 | 5*6 _*2 | 7*3 6 5*4 | 6*2 5 4 3*4 | 4*2 3 2 7,*2 2*2 | 1*6 _*2`
  const b = `5*4 1'*4 | 2'*3 1' 7*4 | 6*4 7*2 5*2 | 4*6 _*2 | 4*4 6*4 | 5*2 4 3 2*4 | 3*3 4 2*4 | 5,*6 _*2`
  const pa = `1 3 5 | 7, 2 4 | 4, 6, 1 | 1 3 5 | 5, 7, 2 | 4, 6, 1 | 7, 2 4 | 1 3 5`
  const pb = `1 3 5 | 7, 2 4 | 4, 6, 1 | 7, 2 4 | 4, 6, 1 | 5, 7, 2 | 3, 5, 7, | 5, 7, 2`
  const prog = join(pa, pb, pa)
  return {
    id: 'unknown-sea', title: 'Unerforschte Welt', bars: 24, key, prog, space: 'nebel',
    stems: {
      base: [
        figure('harp', prog, "a c a' b' c' b' a' c", -26, -12, { pan: -0.3, send: 0.45 }),
        hold('choir', prog, -28, -24, { pan: 0.05, send: 0.6 }),
        hold('cellos', roots(prog), -30, -24, { pan: 0.15, send: 0.4 }),
        play('glass', tile('5*8 | 5*8 | _*8 | _*8', 24), -38, 12, { pan: 0.4, send: 0.6 }),
        drum(small, 'o... | .... | .... | .... | .... | ....', 24, -36, { send: 0.4 }),
      ],
      melody: [
        play('flute', join(a, b), -20.5, 0, { pan: 0.08, send: 0.42 }),
        play('ney', a, -21, 0, { pan: -0.05, send: 0.42, from: 16 }),
        play('psaltery', a, -29, 12, { pan: 0.35, send: 0.5, from: 16 }),
      ],
      drums: [
        drum(frame, 'B.....b. | ....h.b. | B.....b. | ..h.h.b.', 24, -27.5, { pan: 0, send: 0.4 }),
        drum(small, 'x.....x.....x...', 24, -41, { pan: -0.45, send: 0.3 }),
      ],
      danger: [
        play('celloSpic', tile('1 1 2 1 1 b2 1 1 | 1 1 2 1 3 b2 1 7,', 24), -23.5, -24, { pan: -0.2, send: 0.35 }),
        hold('celloTrem', tile("1 b2 | 1 b2 | 1 b5 | 1 b2", 24), -28.5, -12, { pan: 0.25, send: 0.5 }),
        play('horn', tile('_*4 5*2 b6*2 | 5*8 | _*4 b5*2 4*2 | b2*8', 24), -27.5, -12, { pan: 0.3, send: 0.55 }),
        drum({ ...big, ...frame }, 'G..B..GB | G..BG..B', 24, -25, { send: 0.4 }),
      ],
    },
  }
}

export const places = [basra, nhill, ayr, souan, bur, thievesCave, piratesCave, knownSea, unknownSea]
