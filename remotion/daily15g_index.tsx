import React from 'react';
import {AbsoluteFill, Composition, Img, interpolate, OffthreadVideo, Sequence, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import gsap from 'gsap';
import {z} from 'zod';
import motionPresets from '../media_pilot/motion_presets.json';
import {StudioRepairDiagram} from './studio_repair_diagram';

const fps = 30;
const shot = z.object({
  id: z.string(), start: z.number(), end: z.number(), title: z.string(), proof: z.array(z.string()),
  image: z.string().nullable(), footage: z.string().nullable(), label: z.string(), credit: z.string(),
  rate: z.number(), layout: z.number(),
  motion: z.enum(['push', 'reveal', 'track', 'wide', 'macro', 'native', 'drift']).default('push'),
  focus: z.tuple([z.number().min(0).max(100), z.number().min(0).max(100)]).default([50, 50]),
  layers: z.array(z.object({name: z.string(), travel: z.number().min(0).max(12)})).max(2).optional(),
  openingEffect: z.literal('lines-reveal').optional(),
  titleStyle: z.literal('product').optional(),
  captionShade: z.boolean().optional(),
  contextTitle: z.string().optional(),
  diagram: z.string().optional(),
});
const color = z.string().regex(/^#[a-fA-F0-9]{6}$/);
const theme = z.object({ink: color, accent: color, light: color});
const safeArea = z.object({
  left: z.number().int().min(54).max(200), right: z.number().int().min(54).max(240),
  titleTop: z.number().int().min(190).max(435), captionTop: z.number().int().min(1420).max(1515),
});
const cue = z.object({start: z.number(), end: z.number(), text: z.string(), wordStarts: z.array(z.number())});
const schema = z.object({
  brand: z.string().min(1), frames: z.number(), shots: z.array(shot), captions: z.array(cue),
  look: theme.optional(), safeArea: safeArea.optional(),
  language: z.string().regex(/^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$/).optional(),
});
type Props = z.infer<typeof schema>;
type Shot = z.infer<typeof shot>;
type Theme = z.infer<typeof theme>;
type SafeArea = z.infer<typeof safeArea>;
const ease = gsap.parseEase('sine.inOut');
const themes: Record<string, Theme> = {
  tarih: {ink: '#211915', light: '#ffd7a0', accent: '#b78148'},
  bakim: {ink: '#201218', light: '#ffe5e8', accent: '#eb9cb4'},
};
const defaultArea = {left: 108, right: 122, titleTop: 286, captionTop: 1468};

const Scene: React.FC<{shot: Shot; theme: Theme; safe: SafeArea; brand: string}> = ({shot: s, theme: palette, safe, brand}) => {
  const frame = useCurrentFrame();
  // A still photo never stands frozen: 'native' only means "no camera" for footage.
  const motion = s.motion === 'native' && !s.footage && !s.diagram ? 'wide' : s.motion ?? 'push';
  // Footage gets a slow camera push of its own (1.03 → 1.09) so stock clips read as one graded film.
  const filmed = Boolean(s.footage) && !s.diagram;
  const beauty = brand === 'bakim';
  const focus = s.focus ?? [50, 50];
  const fraction = frame / Math.max(1, s.end - s.start - 1);
  const t = motion === 'drift' ? fraction : ease(fraction);
  const zoom = {
    push: 1.12 + t * .34, reveal: 1.30 - t * .20, track: 1.26 + t * .10,
    wide: 1.04 + t * .10, macro: 2.22 + t * .35, native: filmed ? 1.03 + t * .06 : 1, drift: 1.20 + t * .15,
  }[motion];
  const slide = motion === 'track' ? -110 + 220 * t : motion === 'macro' ? 145 - 160 * t : motion === 'drift' ? -76 + 152 * t : 0;
  const rise = motion === 'macro' ? -120 + 105 * t : 0;
  const media: React.CSSProperties = {
    width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${focus[0]}% ${focus[1]}%`,
    transform: `translate(${slide}px,${rise}px) scale(${zoom})`,
    // Photographs get a gentle film grade. Footage is graded too: beauty gets a soft, warm, glossy
    // look; history clips share the photo grade so every scene belongs to one film.
    ...(s.image || filmed ? {filter: beauty
      ? 'contrast(1.05) saturate(1.10) brightness(1.04) sepia(.06) hue-rotate(-4deg)'
      : 'contrast(1.12) saturate(1.14) brightness(1.03) sepia(.08)'} : {}),
  };
  const opening = motionPresets['lines-reveal'];
  const titleProgress = ease(Math.min(1, frame / (s.openingEffect ? opening.duration_ms * fps / 1000 : 14)));
  return <AbsoluteFill style={{backgroundColor: palette.ink, color: '#fff9ed', fontFamily: 'DejaVu Sans,sans-serif', overflow: 'hidden'}}>
    {s.diagram ? <StudioRepairDiagram topic={s.diagram} index={s.layout} progress={fraction}
      brand={brand} proof={s.proof}/> :
    s.footage ? <OffthreadVideo src={staticFile(s.footage)} muted playbackRate={s.rate} style={media}/> :
      s.image ? <>
        <Img src={staticFile(s.image)} style={media}/>
        {s.layers?.map(layer => <Img key={layer.name} src={staticFile(layer.name)} style={{
          ...media, position: 'absolute', inset: 0,
          transform: `translate(${slide + layer.travel * (2 * t - 1)}px,${rise}px) scale(${zoom})`,
        }}/>)}
      </> :
      <AbsoluteFill style={{
        background: `radial-gradient(ellipse at ${34 + 24 * t}% 39%,${palette.accent}90,${palette.ink} 65%),${palette.ink}`,
        justifyContent: 'center', padding: '0 128px 200px',
      }}>
        <svg aria-hidden width="1080" height="1920" viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}} fill="none">
          <path d="M -50,1370 Q 360,510 1180,625 M -80,1450 Q 390,590 1180,690" stroke={palette.light}
            strokeWidth="2" strokeOpacity=".48" strokeDasharray="2400" strokeDashoffset={1200 - t * 900}/>
        </svg>
        {s.proof.map((point, i) => <div key={`${i}-${point}`} style={{
          fontFamily: 'DejaVu Serif,serif', position: 'relative', margin: '18px 0', maxWidth: 770,
          fontSize: i === 0 ? 73 : 45, lineHeight: 1.14, color: i === 0 ? '#fff9ed' : palette.light,
          opacity: Math.min(1, Math.max(0, (frame - i * 11) / 12)), textShadow: '0 4px 19px #191012',
        }}>{point}</div>)}
      </AbsoluteFill>}
    {(s.image || filmed) && <AbsoluteFill style={{
      background: beauty ? 'radial-gradient(ellipse 82% 66% at 50% 42%, transparent 60%, #1d0f168f 100%)'
        : 'radial-gradient(ellipse 78% 62% at 50% 42%, transparent 55%, #0a0706b8 100%)', pointerEvents: 'none',
    }}/>}
    {beauty && filmed && <AbsoluteFill style={{
      // A slow rose light leak drifting across the upper frame, kept clear of the caption band.
      background: `radial-gradient(ellipse 70% 38% at ${18 + 64 * t}% 14%, #ffc9d633, transparent 70%)`,
      mixBlendMode: 'screen', pointerEvents: 'none',
    }}/>}
    {s.image && <svg aria-hidden width="1080" height="1920" style={{position: 'absolute', inset: 0, opacity: .07,
      mixBlendMode: 'overlay', pointerEvents: 'none'}}>
      <filter id={`grain-${s.id}`}><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"
        seed={frame % 17}/></filter>
      <rect width="1080" height="1920" filter={`url(#grain-${s.id})`}/>
    </svg>}
    {motion === 'drift' && <AbsoluteFill style={{
      background: `radial-gradient(ellipse 90% 105% at ${-32 + 164 * t}% 38%, ${palette.light}62, transparent 72%)`,
      mixBlendMode: 'screen', pointerEvents: 'none',
    }}/>}
    {/* One caption band for every scene: the narrower photo band (8 Dec) made phone-size caption
        checks miss captions over bright photos (33/34, 30/33 measured), so it was withdrawn. */}
    <AbsoluteFill style={{background: 'linear-gradient(to bottom,#0b0909a8 0%,transparent 22%,transparent 56%,#0b0909a0 70%,#0b0909f8 80%,#0b0909e8 89%,#0b09097a 100%)'}}/>
    {s.captionShade && <AbsoluteFill style={{background: 'linear-gradient(to bottom,transparent 63%,#100c0cb8 73%,#100c0ce8 84%,transparent 100%)'}}/>}
    {s.contextTitle && s.footage && <div dir="auto" style={{
      position: 'absolute', top: 434, left: safe.left, right: safe.right,
      fontFamily: 'DejaVu Serif,serif', fontSize: 105, lineHeight: 1.02,
      color: palette.light, textShadow: '0 3px 22px #100c0cee',
      transform: `translateY(${(1 - ease(Math.min(1, frame / 16))) * 20}px)`,
    }}>{s.contextTitle}</div>}
    {s.start === 0 && <div dir="auto" style={{
      position: 'absolute', top: s.titleStyle === 'product' ? 437 : safe.titleTop,
      left: s.titleStyle === 'product' ? 448 : safe.left, right: safe.right,
      textShadow: '0 3px 24px #130d0cee', fontFamily: 'DejaVu Serif,serif',
      fontSize: s.titleStyle === 'product' ? 62 : 77, lineHeight: 1.04, color: '#fff9ed',
      opacity: s.openingEffect ? .65 + titleProgress * .35 : 1,
      transform: `translateY(${(s.openingEffect ? opening.distance_px : 12) * (1 - titleProgress)}px)`,
    }}>{s.title}</div>}
    <div style={{
      position: 'absolute', top: safe.titleTop - 44, left: safe.left, right: safe.right,
      fontSize: 23, fontWeight: 700, letterSpacing: 1, color: palette.light,
      textShadow: '0 2px 12px #141011, 0 2px 4px #141011',
    }}>{[s.label, s.credit].filter(Boolean).join(' · ')}</div>
  </AbsoluteFill>;
};

const Reel: React.FC<Props> = ({brand, shots, captions, look, language = 'tr', safeArea: safe = defaultArea}) => {
  const frame = useCurrentFrame();
  const at = frame / fps;
  const caption = captions.find(item => item.start <= at && at < item.end);
  const palette = look ?? (Object.hasOwn(themes, brand) ? themes[brand] : themes.tarih);
  const active = caption?.wordStarts.reduce((index, start, i) => start <= at ? i : index, -1);
  const total = shots.length ? Math.max(...shots.map(s => s.end)) : 1;
  // Retention edit (owner, 16 Dec: "dopamin kurgusu"): a punch-in on the opening hook, a fill bar that
  // shows how much is left, and captions that pop word by word. Cuts and the caption band stay put,
  // so the quality gates measure exactly as before.
  const punch = interpolate(frame, [0, 14], [1.10, 1], {extrapolateRight: 'clamp'});
  const born = caption ? frame - Math.round(caption.start * fps) : 0;
  const pop = interpolate(born, [0, 2], [0.92, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill lang={language}>
    <AbsoluteFill style={{transform: `scale(${punch})`}}>
    {shots.map(s => <Sequence key={s.id} from={s.start} durationInFrames={s.end - s.start} premountFor={12}>
      <Scene theme={palette} safe={safe} shot={s} brand={brand}/>
    </Sequence>)}
    </AbsoluteFill>
    <div style={{position: 'absolute', top: 0, left: 0, height: 9, width: `${Math.min(100, 100 * frame / total)}%`,
      background: palette.light, boxShadow: '0 0 10px #0008'}}/>
    {caption && <div dir="auto" style={{
      position: 'absolute', top: safe.captionTop, left: safe.left, right: safe.right, color: '#fff9ed',
      textShadow: '0 3px 5px #100c0d, 0 1px 13px #100c0d', fontFamily: 'DejaVu Sans,sans-serif',
      fontWeight: 700, fontSize: 48, lineHeight: 1.16, textAlign: 'center',
      transform: `scale(${pop})`, transformOrigin: '50% 50%',
    }}>{caption.text.split(' ').map((word, i) => <React.Fragment key={i}>
      <span style={{color: i === active ? palette.light : '#fff9ed', display: 'inline-block',
        transform: i === active ? 'scale(1.1)' : 'none'}}>{word}</span>{' '}
    </React.Fragment>)}</div>}
  </AbsoluteFill>;
};

const Root: React.FC = () => <Composition id="DailyReel15G" component={Reel} width={1080} height={1920} fps={fps}
  durationInFrames={1} schema={schema} defaultProps={{brand: 'tarih', frames: 2100, shots: [], captions: []}}
  calculateMetadata={({props}) => ({durationInFrames: props.frames})}/>;
registerRoot(Root);
