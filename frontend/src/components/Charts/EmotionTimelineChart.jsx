import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Dot } from "recharts";

const STATES = ["withdrawn", "avoidant", "tense", "negative", "uncertain", "hesitant", "neutral", "engaged", "positive"];

export default function EmotionTimelineChart({ points, onPointClick }) {
  const data = points.map((p) => ({
    ...p,
    stateIndex: STATES.indexOf(p.emotional_state),
    label: `Segment ${p.segment_index + 1}`,
  }));

  return (
    <ResponsiveContainer width="100%" height={320}>
      <LineChart data={data} margin={{ top: 10, right: 20, bottom: 10, left: 10 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#14121a10" />
        <XAxis dataKey="label" tick={{ fontSize: 11 }} />
        <YAxis
          domain={[0, STATES.length - 1]}
          ticks={STATES.map((_, i) => i)}
          tickFormatter={(v) => STATES[v]}
          tick={{ fontSize: 11 }}
          width={80}
        />
        <Tooltip
          formatter={(_, __, props) => [
            `${props.payload.emotional_state} (confidence ${props.payload.confidence})`,
            props.payload.explanation,
          ]}
        />
        <Line
          type="monotone"
          dataKey="stateIndex"
          stroke="#6b4ce6"
          strokeWidth={2}
          dot={(props) => (
            <Dot
              {...props}
              r={5}
              fill="#6b4ce6"
              onClick={() => onPointClick && onPointClick(data[props.index])}
              style={{ cursor: "pointer" }}
            />
          )}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
