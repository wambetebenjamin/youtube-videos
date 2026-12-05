import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Psalm 23 Motion — Pure Code, Zero Static Images
// Midnight-blue gradient + drifting orbs + vector metaphors + word pill highlight

const COLORS = {
  midnight: "#0a1428",
  royal: "#1e3a6b",
  deep: "#0f2040",
  sky: "#7ec8e3",
  skySoft: "#b8e0f0",
  white: "#f8fbff",
  muted: "rgba(255,255,255,0.55)",
  cardBg: "rgba(255,255,255,0.08)",
  cardBorder: "rgba(255,255,255,0.14)",
};

// Word type with timing (seconds)
type Word = { text: string; start: number; end: number };
type Chapter = {
  id: string;
  verseLabel: string;
  verseRef: string;
  words: Word[];
  metaphor: "water" | "staff" | "valley" | "cup" | "doorway" | "pasture";
  bgAccent: string;
};

// Helper: estimate word timings from total duration (simple char-proportional)
// For sample we hardcode to match actual voice_full.mp3 ~39s
function buildWords(text: string, startT: number, duration: number): Word[] {
  const tokens = text.split(" ");
  const totalChars = tokens.reduce((s, w) => s + w.length, 0);
  let cur = startT;
  return tokens.map((w) => {
    const d = (w.length / totalChars) * duration;
    const item = { text: w, start: cur, end: cur + d };
    cur += d;
    return item;
  });
}

// Chapters aligned to our 39s voice_full (2s silence + 10.15 + 11.22 + 8.10 + 7.5)
const CHAPTERS: Chapter[] = [
  {
    id: "intro",
    verseLabel: "Psalm 23 — Intro",
    verseRef: "The Lord is My Shepherd",
    words: buildWords(
      "The Lord is my shepherd I shall not want He makes me lie down in green pastures He leads me beside still waters He restores my soul",
      2.0,
      10.15
    ),
    metaphor: "pasture",
    bgAccent: "#2a5a8a",
  },
  {
    id: "valley",
    verseLabel: "Verse 4",
    verseRef: "Even in the darkest valley",
    words: buildWords(
      "Even though I walk through the valley of the shadow of death I will fear no evil for You are with me Your rod and Your staff they comfort me",
      12.3,
      11.22
    ),
    metaphor: "valley",
    bgAccent: "#1a2f5a",
  },
  {
    id: "table",
    verseLabel: "Verse 5",
    verseRef: "A table before my enemies",
    words: buildWords(
      "You prepare a table before me in the presence of my enemies You anoint my head with oil My cup overflows",
      23.7,
      8.1
    ),
    metaphor: "cup",
    bgAccent: "#1e3a5f",
  },
  {
    id: "home",
    verseLabel: "Verse 6",
    verseRef: "Goodness and mercy follow me",
    words: buildWords(
      "Surely goodness and mercy shall follow me all the days of my life and I will dwell in the house of the Lord forever Amen",
      31.9,
      7.5
    ),
    metaphor: "doorway",
    bgAccent: "#14305a",
  },
];

const DriftingOrbs: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // 5 orbs with slow drift
  const orbs = [
    { x: 12, y: 18, r: 380, c: "rgba(126,200,227,0.10)", speed: 0.18 },
    { x: 78, y: 12, r: 420, c: "rgba(90,140,200,0.12)", speed: 0.22 },
    { x: 85, y: 68, r: 360, c: "rgba(140,180,220,0.09)", speed: 0.16 },
    { x: 15, y: 78, r: 400, c: "rgba(70,110,170,0.11)", speed: 0.20 },
    { x: 50, y: 45, r: 520, c: "rgba(100,150,210,0.06)", speed: 0.12 },
  ];
  return (
    <>
      {orbs.map((o, i) => {
        const dx = Math.sin((frame * o.speed) / fps + i) * 22;
        const dy = Math.cos((frame * o.speed * 0.7) / fps + i * 1.3) * 16;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: `${o.x}%`,
              top: `${o.y}%`,
              width: o.r,
              height: o.r,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${o.c} 0%, transparent 70%)`,
              transform: `translate(${dx}px, ${dy}px)`,
              filter: "blur(1px)",
            }}
          />
        );
      })}
    </>
  );
};

const VectorMetaphor: React.FC<{ type: Chapter["metaphor"]; progress: number }> = ({
  type,
  progress,
}) => {
  const frame = useCurrentFrame();
  // Subtle breathing
  const breath = 1 + Math.sin(frame * 0.04) * 0.012;
  const baseStyle: React.CSSProperties = {
    position: "absolute",
    inset: 0,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    opacity: interpolate(progress, [0, 1], [0.0, 0.18]),
    transform: `scale(${breath})`,
  };

  if (type === "pasture") {
    // Flowing water waves + gentle hills
    return (
      <div style={baseStyle}>
        <svg width="1200" height="520" viewBox="0 0 1200 520" style={{ opacity: 0.9 }}>
          {/* hills silhouette */}
          <path
            d="M0 380 Q200 280 420 340 T820 300 T1200 360 L1200 520 L0 520 Z"
            fill="rgba(255,255,255,0.06)"
          />
          <path
            d="M0 420 Q300 360 560 400 T1000 380 T1200 420 L1200 520 L0 520 Z"
            fill="rgba(255,255,255,0.04)"
          />
          {/* flowing waves - animated dash */}
          {[0, 1, 2].map((i) => (
            <path
              key={i}
              d={`M${-40 + (frame * 0.6) % 80} ${320 + i * 22} Q 200 ${300 + i * 22} 400 ${320 + i * 22} T 800 ${320 + i * 22} T 1240 ${320 + i * 22}`}
              stroke="rgba(126,200,227,0.35)"
              strokeWidth={2}
              fill="none"
              strokeLinecap="round"
              style={{
                opacity: 0.7 - i * 0.18,
              }}
            />
          ))}
          {/* shepherd staff glow */}
          <line
            x1="950"
            y1="160"
            x2="950"
            y2="420"
            stroke="rgba(184,224,240,0.9)"
            strokeWidth="3"
            strokeLinecap="round"
            style={{ filter: "drop-shadow(0 0 10px rgba(126,200,227,0.6))", opacity: 0.85 }}
          />
          <path d="M950 160 C960 130 980 135 985 155" stroke="rgba(184,224,240,0.9)" strokeWidth="3" fill="none" />
          <circle cx="950" cy="420" r="14" fill="none" stroke="rgba(126,200,227,0.5)" strokeWidth="1.5" />
        </svg>
      </div>
    );
  }
  if (type === "valley") {
    return (
      <div style={baseStyle}>
        <svg width="1200" height="520" viewBox="0 0 1200 520" style={{ opacity: 0.95 }}>
          {/* valley cliffs */}
          <path
            d="M0 120 L180 140 L200 520 L0 520 Z"
            fill="rgba(15,30,60,0.95)"
            stroke="rgba(126,200,227,0.18)"
          />
          <path
            d="M1020 110 L1200 120 L1200 520 L1000 520 Z"
            fill="rgba(15,30,60,0.95)"
            stroke="rgba(126,200,227,0.18)"
          />
          {/* path glowing */}
          <path
            d="M200 480 Q600 440 1000 480"
            stroke="rgba(126,200,227,0.9)"
            strokeWidth="2.5"
            fill="none"
            strokeDasharray="8 10"
            style={{ filter: "drop-shadow(0 0 8px rgba(126,200,227,0.7))", opacity: 0.9 }}
          />
          {/* distant light at valley end */}
          <ellipse cx="610" cy="220" rx="90" ry="55" fill="rgba(255,255,255,0.14)" style={{ filter: "blur(18px)" }} />
          <circle cx="610" cy="220" r="4" fill="rgba(255,255,255,0.9)" style={{ filter: "drop-shadow(0 0 10px white)" }} />
        </svg>
      </div>
    );
  }
  if (type === "cup") {
    return (
      <div style={baseStyle}>
        <svg width="520" height="420" viewBox="0 0 520 420" style={{ opacity: 0.95 }}>
          {/* table */}
          <rect x="40" y="300" width="440" height="14" rx="7" fill="rgba(255,255,255,0.12)" />
          {/* cup */}
          <path
            d="M180 120 L180 270 Q180 300 260 300 Q340 300 340 270 L340 120 Z"
            fill="rgba(255,255,255,0.08)"
            stroke="rgba(184,224,240,0.9)"
            strokeWidth="2.2"
          />
          {/* overflow */}
          <path
            d="M340 140 Q360 160 340 190 Q360 210 335 240"
            stroke="rgba(126,200,227,0.85)"
            strokeWidth="3"
            fill="none"
            strokeLinecap="round"
            style={{ filter: "drop-shadow(0 0 6px rgba(126,200,227,0.6))" }}
          />
          <circle cx="335" cy="248" r="6" fill="rgba(126,200,227,0.9)" style={{ filter: "drop-shadow(0 0 8px rgba(126,200,227,0.8))" }} />
          {/* glow inside cup */}
          <ellipse cx="260" cy="180" rx="62" ry="22" fill="rgba(126,200,227,0.22)" />
        </svg>
      </div>
    );
  }
  if (type === "doorway") {
    return (
      <div style={baseStyle}>
        <svg width="520" height="520" viewBox="0 0 520 520" style={{ opacity: 0.95 }}>
          {/* radiant doorway */}
          <path
            d="M160 460 L160 180 Q160 80 260 80 Q360 80 360 180 L360 460"
            fill="none"
            stroke="rgba(184,224,240,0.95)"
            strokeWidth="3.5"
            style={{ filter: "drop-shadow(0 0 14px rgba(126,200,227,0.7))" }}
          />
          {/* inner glow */}
          <path
            d="M175 460 L175 190 Q175 100 260 100 Q345 100 345 190 L345 460"
            fill="rgba(255,255,255,0.07)"
            stroke="rgba(255,255,255,0.18)"
          />
          {/* light rays from doorway */}
          {[0, 1, 2, 3, 4].map((i) => (
            <line
              key={i}
              x1="260"
              y1="140"
              x2={180 + i * 40}
              y2="20"
              stroke="rgba(255,255,255,0.18)"
              strokeWidth="1.2"
              style={{ opacity: 0.5 }}
            />
          ))}
          <ellipse cx="260" cy="460" rx="110" ry="14" fill="rgba(126,200,227,0.18)" style={{ filter: "blur(10px)" }} />
        </svg>
      </div>
    );
  }
  return null;
};

const VerseCalloutCard: React.FC<{ label: string; refText: string; visible: boolean }> = ({
  label,
  refText,
  visible,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 18, stiffness: 120 } });
  const y = interpolate(enter, [0, 1], [14, 0]);
  const op = visible ? enter : 0;
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 12,
        background: "rgba(255,255,255,0.09)",
        border: "1px solid rgba(255,255,255,0.14)",
        backdropFilter: "blur(12px)",
        borderRadius: 999,
        padding: "10px 22px",
        opacity: op,
        transform: `translateY(${y}px)`,
      }}
    >
      <span
        style={{
          background: "rgba(126,200,227,0.22)",
          border: "1px solid rgba(126,200,227,0.35)",
          borderRadius: 999,
          padding: "4px 12px",
          fontSize: 12,
          letterSpacing: "0.14em",
          fontWeight: 800,
          color: COLORS.sky,
          textTransform: "uppercase",
        }}
      >
        {label}
      </span>
      <span style={{ fontSize: 13, fontWeight: 600, color: "rgba(255,255,255,0.9)" }}>{refText}</span>
    </div>
  );
};

const WordPill: React.FC<{ word: string; active: boolean; past: boolean }> = ({ word, active, past }) => {
  const frame = useCurrentFrame();
  const scale = active ? interpolate(frame % 8, [0, 4, 8], [1, 1.04, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return (
    <span
      style={{
        display: "inline-block",
        margin: "6px 5px",
        padding: "8px 14px",
        borderRadius: 999,
        fontSize: 30,
        fontWeight: 700,
        lineHeight: 1,
        color: active ? "#0a1428" : past ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.62)",
        background: active
          ? "linear-gradient(180deg, #b8e0f0 0%, #7ec8e3 100%)"
          : past
          ? "rgba(255,255,255,0.10)"
          : "rgba(255,255,255,0.04)",
        border: active ? "1px solid rgba(255,255,255,0.9)" : "1px solid rgba(255,255,255,0.10)",
        boxShadow: active ? "0 6px 20px rgba(126,200,227,0.45), 0 0 0 1px rgba(255,255,255,0.8) inset" : "none",
        transform: `scale(${scale})`,
        transition: "all 0.22s ease",
      }}
    >
      {word}
    </span>
  );
};

export const Psalm23Motion: React.FC<{ durationSeconds?: number }> = ({ durationSeconds = 42 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Find active chapter
  const activeChapter = CHAPTERS.find((c) => {
    const start = c.words[0]?.start ?? 0;
    const end = c.words[c.words.length - 1]?.end ?? 0;
    return t >= start - 0.4 && t <= end + 0.6;
  }) ?? CHAPTERS[0];

  const chapterProgress = activeChapter
    ? interpolate(t, [activeChapter.words[0].start, activeChapter.words[activeChapter.words.length - 1].end], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  const globalFadeIn = interpolate(frame, [0, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const globalFadeOut = interpolate(frame, [fps * durationSeconds - 20, fps * durationSeconds], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const globalOpacity = Math.min(globalFadeIn, globalFadeOut);

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.midnight, opacity: globalOpacity, overflow: "hidden" }}>
      {/* Midnight-blue gradient */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 900px 700px at 30% 20%, ${COLORS.royal} 0%, transparent 55%),
                       radial-gradient(ellipse 800px 600px at 85% 75%, #162a52 0%, transparent 58%),
                       linear-gradient(180deg, ${COLORS.midnight} 0%, ${COLORS.deep} 50%, #081022 100%)`,
        }}
      />
      <DriftingOrbs />
      {/* Vector metaphor per chapter */}
      <VectorMetaphor type={activeChapter.metaphor} progress={chapterProgress} />
      {/* Subtle vignette */}
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at center, transparent 62%, rgba(5,12,28,0.55) 100%)",
        }}
      />
      {/* Top progress bar */}
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 3, background: "rgba(255,255,255,0.07)" }}>
        <div
          style={{
            width: `${(frame / (fps * durationSeconds)) * 100}%`,
            height: "100%",
            background: `linear-gradient(90deg, ${COLORS.sky} 0%, #b8e0f0 100%)`,
            boxShadow: "0 0 12px rgba(126,200,227,0.7)",
            transition: "width 0.1s linear",
          }}
        />
      </div>

      {/* Center content */}
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "80px 64px", textAlign: "center" }}>
        {/* Verse callout */}
        <div style={{ marginBottom: 22, minHeight: 44, display: "flex", alignItems: "center" }}>
          <VerseCalloutCard label={activeChapter.verseLabel} refText={activeChapter.verseRef} visible={!!activeChapter} />
        </div>

        {/* Word pills */}
        <div style={{ maxWidth: 1160, display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "center" }}>
          {activeChapter.words.map((w, i) => {
            const active = t >= w.start && t <= w.end;
            const past = t > w.end;
            return <WordPill key={i} word={w.text} active={active} past={past} />;
          })}
        </div>

        {/* Subtitle hint */}
        <p
          style={{
            marginTop: 18,
            fontSize: 13,
            letterSpacing: "0.16em",
            textTransform: "uppercase",
            fontWeight: 600,
            color: "rgba(255,255,255,0.42)",
          }}
        >
          Psalm 23 • Pure Motion Graphics • No Static Images
        </p>
      </AbsoluteFill>

      {/* Bottom branding */}
      <div
        style={{
          position: "absolute",
          bottom: 28,
          left: "50%",
          transform: "translateX(-50%)",
          display: "flex",
          gap: 10,
          alignItems: "center",
          background: "rgba(255,255,255,0.07)",
          border: "1px solid rgba(255,255,255,0.12)",
          borderRadius: 999,
          padding: "8px 16px",
          backdropFilter: "blur(8px)",
        }}
      >
        <span style={{ width: 8, height: 8, borderRadius: 999, background: COLORS.sky, display: "inline-block", boxShadow: "0 0 8px rgba(126,200,227,0.9)" }} />
        <span style={{ fontSize: 11, letterSpacing: "0.14em", fontWeight: 700, color: "rgba(255,255,255,0.85)", textTransform: "uppercase" }}>
          Bible Stories at Abba's Table
        </span>
        <span style={{ fontSize: 11, color: "rgba(255,255,255,0.45)" }}>• Psalm 23 Motion</span>
      </div>
    </AbsoluteFill>
  );
};

export const psalm23MotionSchema = {} as any;
export const defaultPsalm23MotionProps = { durationSeconds: 42 };
