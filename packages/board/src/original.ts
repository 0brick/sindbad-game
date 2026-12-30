import type { BoardNode, NodeKind, Point, World } from './types.ts'

const node = (kind: NodeKind, x: number, y: number, next: string, extra?: Pick<BoardNode, 'sea' | 'harbour'>): BoardNode =>
  ({ kind, x, y, next: next.split(' '), ...extra })
const s = Math.SQRT1_2

/**
 * Das Originalbrett, von einem Foto abgelesen: Felder, Wege, Pfeilrichtungen und Küste.
 * Die Lage stimmt auf etwa 1 % der Brettbreite.
 */
export const original: World = {
  width: 1000,
  height: 1000,
  scale: 0.82,
  nodes: {
    'basra': node('city', 157, 160, 'spider-1', { sea: [1, 0] }),

    // Vom Hafen Basra zur Spinne, dort Gabelung
    'spider-1': node('green', 188, 272, 'spider-2'),
    'spider-2': node('green', 231, 352, 'spider-3'),
    'spider-3': node('green', 199, 440, 'spider-4'),
    'spider-4': node('monster', 62, 516, 'souan-1 nhill-1'),

    // Nördlicher Arm über den Riesen nach Souan
    'souan-1': node('green', 163, 540, 'souan-2'),
    'souan-2': node('green', 260, 470, 'souan-3'),
    'souan-3': node('green', 334, 585, 'souan-4'),
    'souan-4': node('monster', 443, 571, 'souan-5'),
    'souan-5': node('green', 583, 512, 'souan-6'),
    'souan-6': node('green', 622, 661, 'souan-7'),
    'souan-7': node('green', 685, 490, 'souan-8'),
    'souan-8': node('green', 733, 565, 'souan'),
    'souan': node('city', 860, 512, 'skull-1', { sea: [-1, 0] }),

    // Westlicher Arm, Gabelung zur Seeschlange oder zum Geist
    'nhill-1': node('green', 102, 637, 'nhill-2'),
    'nhill-2': node('green', 58, 768, 'nhill-3'),
    'nhill-3': node('green', 133, 844, 'nhill-4'),
    'nhill-4': node('green', 196, 665, 'nhill-5 ayr-1'),
    'nhill-5': node('green', 194, 898, 'nhill-6'),
    'nhill-6': node('monster', 290, 844, 'nhill-7'),
    'nhill-7': node('green', 377, 794, 'nhill-8'),
    'nhill-8': node('green', 437, 843, 'nhill'),
    'nhill': node('city', 412, 864, 'coast-1', { sea: [0, -1] }),

    // Vom Geist nach Ayr, Querverbindung nach Souan
    'ayr-1': node('monster', 306, 729, 'ayr-2'),
    'ayr-2': node('green', 440, 691, 'souan-6 ayr-3'),
    'ayr-3': node('green', 505, 741, 'ayr-4'),
    'ayr-4': node('green', 590, 759, 'ayr-5'),
    'ayr-5': node('green', 656, 704, 'ayr-6'),
    'ayr-6': node('green', 666, 815, 'ayr-7'),
    'ayr-7': node('green', 740, 654, 'ayr-8'),
    'ayr-8': node('green', 815, 745, 'ayr'),
    'ayr': node('city', 838, 848, 'souan', { sea: [-s, -s] }),

    // Von Nhill an der Südküste entlang nach Ayr
    'coast-1': node('green', 544, 829, 'coast-2'),
    'coast-2': node('green', 592, 910, 'coast-3'),
    'coast-3': node('pirates', 708, 916, 'coast-4'),
    'coast-4': node('green', 756, 818, 'ayr'),

    // Totenkopfinseln, Gabelung über die gelbe oder die grüne Seite nach Bur
    'skull-1': node('pirates', 770, 503, 'skull-2'),
    'skull-2': node('pirates', 831, 393, 'skull-3'),
    'pirates-cave': node('cave', 905, 290, 'skull-3'),
    'skull-3': node('pirates', 732, 367, 'east-1 bur-1'),
    'east-1': node('yellow', 694, 291, 'east-2', { harbour: [0.9, -0.42] }),
    'east-2': node('yellow', 738, 194, 'bur', { harbour: [0.94, -0.34] }),
    'bur-1': node('green', 619, 370, 'bur-2'),
    'bur-2': node('green', 585, 295, 'bur-3'),
    'bur-3': node('green', 605, 215, 'bur'),
    'bur': node('city', 632, 160, 'home-1', { sea: [0, 1] }),

    // Bekannte Welt, von Bur zurück nach Basra
    'home-1': node('yellow', 527, 168, 'home-2', { harbour: [-1, -0.1] }),
    'home-2': node('yellow', 553, 268, 'home-3', { harbour: [-1, 0] }),
    'home-3': node('yellow', 555, 405, 'home-4'),
    'thieves-cave': node('cave', 470, 400, 'home-4'),
    'home-4': node('yellow', 412, 464, 'home-5'),
    'home-5': node('yellow', 326, 350, 'home-6 west-1'),
    'home-6': node('yellow', 288, 204, 'home-7'),
    'west-1': node('yellow', 398, 304, 'west-2', { harbour: [1, 0] }),
    'west-2': node('yellow', 408, 216, 'home-7', { harbour: [0.7, -0.7] }),
    'home-7': node('yellow', 330, 128, 'home-8', { harbour: [0.1, -1] }),
    'home-8': node('yellow', 198, 103, 'basra'),
  },
  figures: {
    'spider': 'spider-4',
    'giant': 'souan-4',
    'genie': 'ayr-1',
    'serpent': 'nhill-6',
    'pirates-1': 'skull-1',
    'pirates-2': 'skull-2',
    'pirates-3': 'skull-3',
    'pirates-4': 'coast-3',
  },
  land: [
    { ground: 'desert', outline: [[-20, -20], [167, -20], [160, 25], [137, 75], [130, 100], [128, 215], [144, 270], [150, 310], [171, 332], [169, 354], [146, 400], [112, 433], [50, 468], [-20, 498]] },
    { ground: 'desert', outline: [[218, -20], [240, 25], [267, 50], [287, 104], [317, 123], [346, 121], [362, 146], [383, 167], [394, 206], [421, 221], [434, 237], [412, 246], [406, 300], [404, 346], [390, 392], [417, 412], [454, 421], [485, 410], [490, 371], [521, 292], [554, 262], [508, 225], [504, 183], [521, 137], [571, 121], [692, 133], [733, 154], [750, 183], [742, 217], [708, 254], [706, 296], [723, 317], [731, 292], [762, 275], [800, 233], [850, 196], [892, 179], [898, 121], [917, 112], [915, 67], [992, 75], [1020, 80], [1020, -20]] as Point[] },
    { ground: 'desert', outline: [[1020, 325], [987, 337], [967, 375], [919, 400], [917, 437], [892, 458], [885, 512], [869, 575], [867, 612], [854, 654], [858, 696], [892, 708], [875, 783], [883, 817], [850, 870], [812, 898], [762, 925], [742, 954], [717, 987], [700, 1020], [1020, 1020]] },
    { ground: 'jungle', outline: [[-20, 885], [25, 925], [58, 954], [112, 956], [167, 942], [196, 925], [258, 912], [270, 897], [258, 885], [300, 885], [333, 892], [420, 890], [500, 904], [506, 917], [533, 958], [596, 987], [610, 1020], [-20, 1020]] },
  ],
}
