import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, spring, interpolate} from 'remotion';

// Publicité « tarjeta de fidelidad » (espagnol). Les temps suivent la voix (Piper) posée ensuite par ffmpeg.
const S = 30; // fps
const T = {hook: 0, carte: 3.2, sellos: 6.2, premio: 10.8, negocios: 12.9, cta: 17.0, fin: 20.5};
const F = 'Inter Display, Inter, system-ui, sans-serif';
const JAUNE = '#FFC928', ROUGE = '#D4142A', FOND = '#120E0B';
const cl = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

const NEG = [
  {n: 'Barbería', i: '✂️', c: '#1E2A3A', p: 'Corte GRATIS'},
  {n: 'Kebab', i: '🥙', c: '#2A1D14', p: 'Kebab GRATIS'},
  {n: 'Cafetería', i: '☕', c: '#3B2A20', p: 'Café GRATIS'},
  {n: 'Panadería', i: '🥐', c: '#4A3418', p: 'Barra GRATIS'},
  {n: 'Restaurante', i: '🍽️', c: '#2B1820', p: 'Postre GRATIS'},
  {n: 'Uñas', i: '💅', c: '#3A1E33', p: 'Manicura GRATIS'},
];

const Pop: React.FC<{d?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({d = 0, children, style}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f - d, fps, config: {damping: 10, stiffness: 170}});
  return <div style={{transform: `scale(${s})`, opacity: s > 0.02 ? 1 : 0, ...style}}>{children}</div>;
};

const Gros: React.FC<{children: React.ReactNode; c?: string; t?: number}> = ({children, c = '#fff', t = 104}) => (
  <div style={{fontFamily: F, fontWeight: 900, fontSize: t, lineHeight: 1.02, color: c, textAlign: 'center', letterSpacing: -1,
    textShadow: '0 6px 24px rgba(0,0,0,.55)'}}>{children}</div>
);

// La carte (même dessin que la démo en ligne)
const Carte: React.FC<{sellos: number; neg: typeof NEG[0]; premio?: boolean}> = ({sellos, neg, premio}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  return (
    <div style={{width: 860, borderRadius: 44, padding: '46px 48px 40px', background: `repeating-linear-gradient(135deg, ${neg.c} 0 40px, #00000022 40px 80px), ${neg.c}`,
      boxShadow: '0 30px 80px rgba(0,0,0,.6)', color: '#fff', fontFamily: F}}>
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
        <div><div style={{fontSize: 60, fontWeight: 900}}>{neg.n} Demo</div>
          <div style={{fontSize: 30, opacity: .75, marginTop: 6}}>Tu tarjeta de fidelidad · en tu móvil</div></div>
        <div style={{fontSize: 84}}>{neg.i}</div>
      </div>
      <div style={{display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 26, marginTop: 44}}>
        {Array.from({length: 8}).map((_, k) => {
          const lleno = k < sellos; const regalo = k === 7;
          const s = lleno ? spring({frame: f - k * 0, fps, config: {damping: 9}}) : 1;
          return <div key={k} style={{aspectRatio: '1', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 70,
            border: lleno ? 'none' : `5px dashed ${regalo ? '#fff' : '#ffffff55'}`, background: lleno ? JAUNE : 'transparent',
            boxShadow: lleno ? '0 0 30px #FFC92877' : 'none', transform: `scale(${lleno ? s : 1})`}}>{lleno ? (regalo ? '🎁' : neg.i) : regalo ? '🎁' : ''}</div>;
        })}
      </div>
      <div style={{fontSize: 40, marginTop: 40, fontWeight: 700}}>
        {premio ? <span style={{color: JAUNE, fontWeight: 900}}>🎉 ¡{neg.p}!</span>
          : <>Te faltan <span style={{color: JAUNE, fontWeight: 900}}>{8 - sellos}</span> para tu <span style={{color: JAUNE, fontWeight: 900}}>premio</span>.</>}
      </div>
    </div>
  );
};

// Un sello qui arrive : la carte est redessinée avec un tampon de plus, qui « pope »
const CarteAnimee: React.FC<{de: number; a: number; dur: number; neg: typeof NEG[0]}> = ({de, a, dur, neg}) => {
  const f = useCurrentFrame();
  const n = Math.min(a, de + Math.floor(f / (dur / (a - de))));
  return <Sequence from={0} key={n}><AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Carte sellos={n} neg={neg} premio={n >= 8} /></AbsoluteFill></Sequence>;
};

const Confettis: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill>{Array.from({length: 70}).map((_, k) => {
    const x = (k * 137) % 1080, v = 9 + (k % 7) * 2, y = -80 + f * v - (k % 11) * 40, r = f * (k % 2 ? 9 : -7);
    const col = [JAUNE, ROUGE, '#fff', '#3DDC84'][k % 4];
    return <div key={k} style={{position: 'absolute', left: x, top: y, width: 18, height: 30, background: col, borderRadius: 4, transform: `rotate(${r}deg)`}} />;
  })}</AbsoluteFill>;
};

export const PubCarte: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const fr = (s: number) => Math.round(s * S);
  const kebab = NEG[1];
  const montee = spring({frame: f - fr(T.carte), fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 50% 35%, #2A1C12 0%, ${FOND} 70%)`}}>
      {/* 1. Accroche */}
      <Sequence from={0} durationInFrames={fr(T.carte)}>
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 50, paddingBottom: 200, paddingLeft: 60, paddingRight: 60}}>
          <Pop><Gros t={112}>¿TUS<br/>CLIENTES<br/><span style={{color: JAUNE}}>VUELVEN?</span></Gros></Pop>
          <Pop d={fr(1.3)}><Gros t={62} c="#ffffffcc">…o se van<br/>a la competencia 😬</Gros></Pop>
        </AbsoluteFill>
      </Sequence>
      {/* 2-4. La carte : arrive, se remplit, premio */}
      <Sequence from={fr(T.carte)} durationInFrames={fr(T.negocios - T.carte)}>
        <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}>
          <Gros t={74}>Tarjeta de fidelidad<br/><span style={{color: JAUNE}}>en su móvil</span></Gros>
        </AbsoluteFill>
        <AbsoluteFill style={{transform: `translateY(${(1 - montee) * 900 + 60 + Math.sin(f / 9) * 14}px) rotate(${Math.sin(f / 13) * 1.2}deg)`}}>
          <Sequence from={0} durationInFrames={fr(T.sellos - T.carte)}><AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}><Carte sellos={0} neg={kebab} /></AbsoluteFill></Sequence>
          <Sequence from={fr(T.sellos - T.carte)} durationInFrames={fr(T.premio - T.sellos)}><CarteAnimee de={0} a={7} dur={fr(4.2)} neg={kebab} /></Sequence>
          <Sequence from={fr(T.premio - T.carte)}><CarteAnimee de={8} a={8} dur={1} neg={kebab} /></Sequence>
        </AbsoluteFill>
        <Sequence from={fr(T.sellos - T.carte)} durationInFrames={fr(T.premio - T.sellos)}>
          <AbsoluteFill style={{alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 420, flexDirection: 'column', gap: 18}}>
            <div style={{display: 'flex', gap: 22}}>
              {['✅ Sin app', '✅ Sin papel', '✅ Con un QR'].map((t, k) => <Pop key={t} d={k * 12}><div style={{fontFamily: F, fontWeight: 800, fontSize: 40, color: '#fff', background: '#ffffff1f', padding: '14px 24px', borderRadius: 999}}>{t}</div></Pop>)}
            </div>
          </AbsoluteFill>
        </Sequence>
        <Sequence from={fr(T.premio - T.carte)}><Confettis /></Sequence>
      </Sequence>
      {/* 5. Tous les commerces */}
      <Sequence from={fr(T.negocios)} durationInFrames={fr(T.cta - T.negocios)}>
        <AbsoluteFill style={{alignItems: 'center', paddingTop: 300}}><Gros t={74}>Para <span style={{color: JAUNE}}>cualquier</span> negocio</Gros></AbsoluteFill>
        {NEG.map((n, k) => {
          const d = fr((T.cta - T.negocios) / NEG.length);
          return <Sequence key={n.n} from={k * d} durationInFrames={d}>
            <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingTop: 120}}><Pop><Carte sellos={5} neg={n} /></Pop></AbsoluteFill>
          </Sequence>;
        })}
      </Sequence>
      {/* 6. Appel : commente TARJETA */}
      <Sequence from={fr(T.cta)}>
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', gap: 34, paddingBottom: 260}}>
          <Pop><Gros t={96}>COMENTA</Gros></Pop>
          <Pop d={6}><div style={{fontFamily: F, fontWeight: 900, fontSize: 150, color: FOND, background: JAUNE, padding: '18px 54px', borderRadius: 34,
            transform: `scale(${1 + 0.04 * Math.sin((f - fr(T.cta)) / 4)})`, boxShadow: '0 20px 60px #FFC92855'}}>TARJETA</div></Pop>
          <Pop d={18}><Gros t={60} c="#ffffffdd">y te envío la demo 👇</Gros></Pop>
        </AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};
