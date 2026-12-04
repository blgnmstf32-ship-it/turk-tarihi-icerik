import React from 'react';

type ObjectName = 'tablet' | 'envelope' | 'silver' | 'seal' | 'shelf' | 'wax' | 'shell' | 'metal' |
  'brush' | 'drop' | 'towel' | 'table' | 'wand' | 'bottle' | 'hand' | 'eye' |
  'gear' | 'orbit' | 'ship' | 'island' | 'pig' | 'chart' | 'brick' | 'strand' | 'air';
type View = {primary: ObjectName; secondary?: ObjectName; layout: number};
const views: Record<string, View[]> = {
  'antikythera-disli': [
    {primary: 'gear', secondary: 'orbit', layout: 0}, {primary: 'ship', secondary: 'island', layout: 2},
    {primary: 'metal', secondary: 'gear', layout: 5}, {primary: 'chart', secondary: 'metal', layout: 1},
    {primary: 'orbit', secondary: 'gear', layout: 4}, {primary: 'orbit', layout: 9},
    {primary: 'chart', secondary: 'orbit', layout: 3}, {primary: 'metal', secondary: 'chart', layout: 8},
    {primary: 'gear', secondary: 'gear', layout: 6}, {primary: 'orbit', secondary: 'ship', layout: 7},
  ],
  'pig-war-1859': [
    {primary: 'pig', secondary: 'island', layout: 2}, {primary: 'pig', secondary: 'table', layout: 7},
    {primary: 'envelope', secondary: 'pig', layout: 8}, {primary: 'island', secondary: 'chart', layout: 0},
    {primary: 'chart', secondary: 'island', layout: 6}, {primary: 'ship', secondary: 'island', layout: 1},
    {primary: 'island', secondary: 'envelope', layout: 5}, {primary: 'envelope', secondary: 'chart', layout: 3},
    {primary: 'pig', secondary: 'chart', layout: 4}, {primary: 'chart', secondary: 'pig', layout: 9},
  ],
  'cilt-bariyeri-katmanlari': [
    {primary: 'brick', secondary: 'drop', layout: 9}, {primary: 'drop', secondary: 'brick', layout: 0},
    {primary: 'brick', layout: 2}, {primary: 'brick', secondary: 'bottle', layout: 3},
    {primary: 'drop', secondary: 'air', layout: 6}, {primary: 'hand', secondary: 'bottle', layout: 1},
    {primary: 'towel', secondary: 'drop', layout: 8}, {primary: 'hand', secondary: 'chart', layout: 5},
    {primary: 'brick', secondary: 'chart', layout: 4}, {primary: 'chart', secondary: 'bottle', layout: 7},
  ],
  'nazik-sac-bakimi': [
    {primary: 'strand', secondary: 'towel', layout: 0}, {primary: 'bottle', secondary: 'drop', layout: 8},
    {primary: 'strand', secondary: 'hand', layout: 5}, {primary: 'bottle', secondary: 'strand', layout: 6},
    {primary: 'towel', secondary: 'strand', layout: 2}, {primary: 'hand', secondary: 'strand', layout: 1},
    {primary: 'air', secondary: 'strand', layout: 9}, {primary: 'strand', secondary: 'air', layout: 3},
    {primary: 'chart', secondary: 'drop', layout: 7}, {primary: 'envelope', secondary: 'strand', layout: 4},
  ],
  'kultepe-kil-borc-kaydi': [
    {primary: 'tablet', layout: 0}, {primary: 'tablet', secondary: 'hand', layout: 1},
    {primary: 'silver', secondary: 'tablet', layout: 2}, {primary: 'envelope', secondary: 'tablet', layout: 3},
    {primary: 'seal', secondary: 'envelope', layout: 4}, {primary: 'tablet', secondary: 'silver', layout: 5},
    {primary: 'tablet', secondary: 'envelope', layout: 6}, {primary: 'shelf', layout: 7},
    {primary: 'seal', layout: 8}, {primary: 'envelope', secondary: 'shelf', layout: 9},
  ],
  'ife-heykel-mum-kalip': [
    {primary: 'wax', secondary: 'metal', layout: 0}, {primary: 'metal', layout: 1},
    {primary: 'shell', secondary: 'metal', layout: 2}, {primary: 'wax', layout: 3},
    {primary: 'shell', secondary: 'wax', layout: 4}, {primary: 'shell', secondary: 'drop', layout: 5},
    {primary: 'metal', secondary: 'shell', layout: 6}, {primary: 'metal', layout: 7},
    {primary: 'wax', secondary: 'metal', layout: 8}, {primary: 'shell', layout: 9},
  ],
  'firca-kurutma-duzeni': [
    {primary: 'table', secondary: 'brush', layout: 0}, {primary: 'brush', layout: 1},
    {primary: 'drop', secondary: 'brush', layout: 2}, {primary: 'brush', secondary: 'drop', layout: 3},
    {primary: 'drop', layout: 4}, {primary: 'towel', secondary: 'brush', layout: 5},
    {primary: 'table', secondary: 'towel', layout: 6}, {primary: 'brush', secondary: 'table', layout: 7},
    {primary: 'hand', secondary: 'brush', layout: 8}, {primary: 'towel', layout: 9},
  ],
  'goz-makyaji-aplikatoru': [
    {primary: 'wand', layout: 0}, {primary: 'eye', secondary: 'bottle', layout: 1},
    {primary: 'hand', secondary: 'wand', layout: 2}, {primary: 'wand', secondary: 'hand', layout: 3},
    {primary: 'wand', secondary: 'bottle', layout: 4}, {primary: 'table', secondary: 'wand', layout: 5},
    {primary: 'bottle', layout: 6}, {primary: 'hand', secondary: 'bottle', layout: 7},
    {primary: 'eye', layout: 8}, {primary: 'bottle', secondary: 'eye', layout: 9},
  ],
};

// Topics without a hand-made list get a brand sequence. Every scene changes its primary object and
// layout, so consecutive scenes never look alike (the quality lab rejects near-identical cuts).
const brandViews: Record<string, View[]> = {
  tarih: [
    {primary: 'tablet', secondary: 'seal', layout: 0}, {primary: 'ship', secondary: 'island', layout: 7},
    {primary: 'seal', secondary: 'envelope', layout: 2}, {primary: 'chart', secondary: 'tablet', layout: 9},
    {primary: 'island', secondary: 'ship', layout: 4}, {primary: 'envelope', secondary: 'chart', layout: 1},
    {primary: 'gear', secondary: 'orbit', layout: 6}, {primary: 'shelf', secondary: 'tablet', layout: 3},
    {primary: 'orbit', secondary: 'gear', layout: 8}, {primary: 'metal', secondary: 'seal', layout: 5},
  ],
  bakim: [
    {primary: 'drop', secondary: 'bottle', layout: 0}, {primary: 'hand', secondary: 'drop', layout: 7},
    {primary: 'bottle', secondary: 'chart', layout: 2}, {primary: 'brick', secondary: 'drop', layout: 9},
    {primary: 'towel', secondary: 'hand', layout: 4}, {primary: 'eye', secondary: 'bottle', layout: 1},
    {primary: 'strand', secondary: 'air', layout: 6}, {primary: 'brush', secondary: 'drop', layout: 3},
    {primary: 'air', secondary: 'brick', layout: 8}, {primary: 'chart', secondary: 'bottle', layout: 5},
  ],
};

const rotation = (topic: string) => Array.from(topic).reduce((sum, c) => (sum * 31 + c.charCodeAt(0)) % 9973, 7) % 10;

// Adjacent scenes alternate between clearly different hues, so every planned cut is visible on screen.
const palette = {
  tarih: {bg: ['#2d2823', '#123a46', '#4a1f1a', '#1f3d26', '#3a2448'], fg: ['#e4b479', '#9fd6e0', '#f0a38a', '#bfe3a6', '#e0c3f0']},
  bakim: {bg: ['#3b2235', '#173540', '#4a2f1a', '#22324a', '#2f3a1e'], fg: ['#edc2ca', '#9fd3e3', '#ffd5b7', '#b9c8ff', '#d6e8a8']},
};

const forms: Record<ObjectName, React.ReactNode> = {
  gear: <><circle r="117" fill="currentColor" fillOpacity=".23"/><circle r="34"/>{Array.from({length: 14}, (_, n) =>
    <rect key={n} x="-14" y="-146" width="28" height="30" fill="currentColor" transform={`rotate(${n*360/14})`}/>)}
    <path d="M0-116v82m0 68v82M-116 0h82m68 0h82M-82-82l58 58m48 48 58 58"/></>,
  orbit: <><ellipse rx="166" ry="83" transform="rotate(-24)"/><circle r="72" fill="currentColor" fillOpacity=".5"/>
    <circle cx="91" cy="-96" r="30" fill="currentColor"/><path d="M-120 113H124m-95-20v42m57-42v42"/></>,
  ship: <><path d="M-157 56h310l-49 60h-200z" fill="currentColor" fillOpacity=".55"/>
    <path d="M0 56v-194m0 0-114 158H0zm18 20 87 121H18zM-170 147q36-24 70 0t70 0 70 0 70 0 70 0"/></>,
  island: <><path d="M-183-47q30-92 110-64 43 24 50 68 7 36-45 84l-45 67-65-43zM45-88q23-52 86-42l40 111-46 108-58-34-28-89z"
    fill="currentColor" fillOpacity=".52"/><path d="M-6-142C-45-46 49-6 14 59S-11 111 8 155" strokeDasharray="11 12"/></>,
  pig: <><ellipse rx="127" ry="75" cy="4" fill="currentColor" fillOpacity=".58"/>
    <path d="M72-38 109-98 120-38 165-1v32l-82 1m-167 27v55m47-45v45m97-44v44m35-54v54M-126-14q-42 15-37-26 25-21 29 7"/>
    <circle r="5" cx="113" cy="-8" fill="currentColor"/></>,
  chart: <><rect x="-151" y="-118" width="302" height="236" rx="12" fill="currentColor" fillOpacity=".2"/>
    <path d="M-116 81V-85m0 166h236m-212-19 62-56 55 22 81-76M-100-42h198m-198 48h198" strokeDasharray="10 6"/></>,
  brick: <>{[0,1,2].map(row => <g key={row} transform={`translate(${row % 2 ? 27 : 0} ${row * 70 - 85})`}>
    {[-125,-26,73].map(x => <rect key={x} x={x} y="0" width="91" height="59" rx="6" fill="currentColor" fillOpacity=".45"/>)}</g>)}</>,
  strand: <>{[-90,-45,0,45,90].map((x,i) => <path key={x} d={`M${x} -145q-18 58 20 110 55 83-14 178`}
    strokeWidth={8+i*2}/>)}</>,
  air: <><path d="M-154-71H62q57-1 41-40-13-29-39-9M-179-2h292q48 0 38 36-7 26-32 20M-154 72H21q32 0 31 25-3 22-27 22"/>
    <circle r="21" cx="-120" cy="-121" fill="currentColor" fillOpacity=".4"/></>,
  tablet: <><path d="M-147-172 Q-74-197 106-162 Q161-138 146 119 Q135 181-111 173 Q-168 144-147-172Z" fill="currentColor" fillOpacity=".75"/><path d="M-105-122H98M-107-63H118M-110-3H103M-90 65H99M-75 121H93" stroke="#322326" strokeDasharray="11 15"/></>,
  envelope: <><path d="M-173-125Q0-178 169-120L152 142Q0 176-179 128Z" fill="currentColor" fillOpacity=".65"/><path d="m-165-113 166 107 159-110M-159 132l122-112m192 113L47 20"/></>,
  silver: <><path d="m-180 24 72-140 91 21 34 133-104 94zm150 59 55-135 136-55 24 137-75 103Z" fill="currentColor" fillOpacity=".6"/><path d="m-180 24 93 108-21-248M25-52 110 133l51-240"/></>,
  seal: <><ellipse rx="150" ry="119" fill="currentColor" fillOpacity=".43"/><ellipse rx="118" ry="88" strokeDasharray="5 12"/><path d="M-56 16Q0-95 62 16Q0 77-56 16ZM-19 12h41"/></>,
  shelf: <><path d="M-192-161v322m388-322v322m-388-118h388m-388 102h388"/><path d="M-149-145h82V6h-82zm126 45H70V6h-93zM89 62h61v65H89zM-121 62h124v65h-124z" fill="currentColor" fillOpacity=".55"/></>,
  wax: <><path d="M-112 3q-44-158 89-191 155-37 151 144 7 126-60 190-70 80-154-18Z" fill="currentColor" fillOpacity=".67"/><path d="m-78-41 47-14m64 0 48 12M12-40l-26 82 28 14M-45 84l82 1" stroke="#452b25"/></>,
  shell: <><path d="M-166-171q150-72 321 10l25 241q-23 120-188 121-145-14-164-143Z" fill="currentColor" fillOpacity=".52"/><path d="M-17-127q121-14 105 130-19 117-103 129-80-31-86-163 0-91 84-96Z" fill="#1e1b22"/><path d="M-17-127V-181m79 290 41 44"/></>,
  metal: <><path d="M-122 9q-38-154 88-193 158-61 169 104Q158 89 60 177q-85 58-166-66Z" fill="currentColor" fillOpacity=".78"/><path d="m-76-29 45-12m65-4 50 15M10-34l-26 83h30m-63 39 83 2m-93-193 2 35m42-51 2 30m43-23v31" stroke="#322821"/></>,
  brush: <><path d="M-8-170-17 128Q-14 170 4 174q21-5 22-45L17-170Z" fill="currentColor" fillOpacity=".58"/><path d="M-25-104Q-93-157-33-208q29-26 62-5 63 50 5 109Z" fill="currentColor"/><path d="M-25-78h55"/></>,
  drop: <><path d="M-1-156Q-134-11-122 69q10 91 118 96Q98 154 108 54q8-72-109-210Z" fill="currentColor" fillOpacity=".58"/><path d="M-73 40q-4 58 44 73"/></>,
  towel: <><path d="M-184-81 89-144 185-12l-53 91-283 48Z" fill="currentColor" fillOpacity=".62"/><path d="m-151 127 20-134 316-5M-94 29l224-32M-101 62 130 20" strokeDasharray="5 10"/></>,
  table: <><path d="M-205-40 121-91l93 49L-94 25Zm111 65v126m265-159v101m-330-104v96"/><path d="M-205-40 121-91l93 49L-94 25Z" fill="currentColor" fillOpacity=".55"/></>,
  wand: <><path d="M-89 138-133 92 14-52l44 45Z" fill="currentColor" fillOpacity=".55"/><path d="m25-40 95-96m-10-18 36 35m-49-22 36 35m-47-22 33 36m-47-23 35 36"/></>,
  bottle: <><path d="M-114-63Q0-88 119-63l10 191q-11 46-127 48-118-4-126-49ZM-99-73v-72h196v72Z" fill="currentColor" fillOpacity=".65"/><path d="M-73-122h147M-69 9h144m-119 32H45"/></>,
  hand: <path d="M-110 7v-99q1-18 17-17 15 0 17 20l8 54-4-115q0-19 18-19 17 0 19 19l8 106 8-131q0-18 18-17 18 1 17 17v127L37-153q5-16 19-13 17 4 14 21L57-30l28-25q31-21 43-2 5 8-5 22L72 75q-23 60-78 72-68-5-85-69Z" fill="currentColor" fillOpacity=".68"/>,
  eye: <><path d="M-188 12Q0-163 187 12 5 156-188 12Z" fill="currentColor" fillOpacity=".34"/><circle cy="8" r="50" fill="currentColor" fillOpacity=".72"/><circle cy="8" r="19" fill="#241721"/><path d="m-127-29-19-28m96-11-5-31m75 22 2-34m63 56 17-26"/></>,
};

const composition = [
  [390, 695, 2.55, -28, 790, 1050, 1.2], [715, 705, 2.5, 26, 235, 975, 1.28],
  [320, 1005, 1.7, 32, 760, 650, 1.75], [555, 675, 2.1, -9, 570, 1080, 1.24],
  [715, 1020, 2.1, -15, 285, 570, 1.5], [310, 650, 1.88, 20, 800, 1020, 1.42],
  [766, 690, 2, -35, 315, 1060, 1.6], [505, 862, 2.85, 7, 860, 537, .85],
  [400, 620, 2.2, -22, 695, 1133, 1.45], [624, 900, 2.1, 34, 250, 635, 1.45],
];

export const StudioRepairDiagram: React.FC<{topic: string; index: number; progress: number; brand: string; proof: string[]}> =
  ({topic, index, progress, brand, proof}) => {
    const fallback = brandViews[brand === 'bakim' ? 'bakim' : 'tarih'];
    const view = views[topic]?.[index] ?? fallback[(index + rotation(topic)) % fallback.length];
    if (!view) return null;
    const [x, y, scale, angle, otherX, otherY, otherScale] = composition[view.layout];
    const colours = palette[brand === 'bakim' ? 'bakim' : 'tarih'];
    const foreground = colours.fg[index % colours.fg.length];
    const background = colours.bg[index % colours.bg.length];
    const travel = (progress - .5) * 54;
    return <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}} aria-hidden>
      <rect width="1080" height="1920" fill={background}/>
      <path d={index % 2 === 0 ? 'M0 100V1210L1080 405V0Z' : 'M0 330V1410L1080 880V200Z'}
        fill={foreground} fillOpacity=".15" transform={`translate(${travel},0)`}/>
      {view.secondary && <g transform={`translate(${otherX - travel} ${otherY}) rotate(${-angle / 2}) scale(${otherScale})`}
        stroke={foreground} strokeWidth="5" strokeLinejoin="round" strokeLinecap="round" color={foreground} fill="none" opacity=".52">{forms[view.secondary]}</g>}
      <g transform={`translate(${x + travel} ${y - travel / 2}) rotate(${angle + travel / 6}) scale(${scale})`}
        stroke={foreground} strokeWidth="5" strokeLinejoin="round" strokeLinecap="round" color={foreground} fill="none">{forms[view.primary]}</g>
      {proof.map((line, i) => <text key={line} x={index % 2 ? 111 : 971} y={1215 + i * 52} fill="#fff8ef"
        textAnchor={index % 2 ? 'start' : 'end'} fontFamily="DejaVu Sans,sans-serif" fontSize={36 - i * 2}
        opacity={Math.min(1, Math.max(0, progress * 15 - i * .9))}>{line}</text>)}
    </svg>;
  };
