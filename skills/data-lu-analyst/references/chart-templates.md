# Chart Templates Reference

Copy the appropriate template into a React artifact. Replace `DATA`, `TITLE`, `X_KEY`, `Y_KEY`
with actual values. All templates use Recharts loaded via CDN default export.

---

## time-series-line — Single metric over time

```jsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from "recharts";

const DATA = [
  { period: "2018", value: 1200 },
  { period: "2019", value: 1350 },
  // ... add forecast points with { period: "2025", value: 1500, forecast: true }
];

const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload?.length) {
    return (
      <div style={{ background: "white", border: "1px solid #ccc", padding: "8px 12px", borderRadius: 6, fontSize: 13 }}>
        <p style={{ margin: 0, fontWeight: 500 }}>{label}</p>
        {payload.map(p => (
          <p key={p.name} style={{ margin: "2px 0", color: p.color }}>
            {p.name}: {p.value?.toLocaleString()}
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export default function Chart() {
  const historical = DATA.filter(d => !d.forecast);
  const forecast = DATA.filter(d => d.forecast);
  const splitPeriod = historical[historical.length - 1]?.period;

  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 4, color: "#003F6B" }}>CHART TITLE</h2>
      <p style={{ fontSize: 12, color: "#666", marginBottom: 16 }}>Source: data.public.lu</p>
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={DATA} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip content={<CustomTooltip />} />
          <Legend />
          {splitPeriod && <ReferenceLine x={splitPeriod} stroke="#aaa" strokeDasharray="4 4" label={{ value: "Forecast →", position: "top", fontSize: 11, fill: "#999" }} />}
          <Line type="monotone" dataKey="value" name="METRIC NAME" stroke="#003F6B" strokeWidth={2} dot={{ r: 3 }} activeDot={{ r: 5 }} connectNulls />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## time-series-multi — Multiple metrics over time

```jsx
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

const DATA = [
  { period: "2018", metric1: 1200, metric2: 340 },
  { period: "2019", metric1: 1350, metric2: 390 },
];

const COLORS = ["#003F6B", "#EF4135", "#1D9E75", "#EF9F27", "#7F77DD"];

export default function Chart() {
  const keys = Object.keys(DATA[0]).filter(k => k !== "period");
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={DATA}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip formatter={(v) => v.toLocaleString()} />
          <Legend />
          {keys.map((k, i) => (
            <Line key={k} type="monotone" dataKey={k} stroke={COLORS[i % COLORS.length]} strokeWidth={2} dot={{ r: 3 }} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## bar-horizontal — Categories ranked by value

```jsx
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Cell, ResponsiveContainer } from "recharts";

const DATA = [
  { label: "Category A", value: 450 },
  { label: "Category B", value: 320 },
].sort((a, b) => b.value - a.value);

export default function Chart() {
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={Math.max(300, DATA.length * 40)}>
        <BarChart data={DATA} layout="vertical" margin={{ left: 120, right: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" horizontal={false} />
          <XAxis type="number" tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <YAxis type="category" dataKey="label" tick={{ fontSize: 12 }} width={110} />
          <Tooltip formatter={(v) => v.toLocaleString()} />
          <Bar dataKey="value" name="VALUE LABEL" radius={[0, 4, 4, 0]}>
            {DATA.map((_, i) => (
              <Cell key={i} fill={i === 0 ? "#EF4135" : "#003F6B"} fillOpacity={1 - i * 0.06} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## bar-grouped — Categories over time (side-by-side)

```jsx
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

const DATA = [
  { period: "2020", cat1: 300, cat2: 180 },
  { period: "2021", cat1: 340, cat2: 210 },
];

export default function Chart() {
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={320}>
        <BarChart data={DATA} barGap={4}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip formatter={(v) => v.toLocaleString()} />
          <Legend />
          <Bar dataKey="cat1" name="SERIES 1" fill="#003F6B" radius={[4, 4, 0, 0]} />
          <Bar dataKey="cat2" name="SERIES 2" fill="#EF4135" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## stacked-bar — Part of whole over time

```jsx
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

const DATA = [
  { period: "2020", seg1: 200, seg2: 150, seg3: 80 },
];
const COLORS = ["#003F6B", "#EF4135", "#1D9E75", "#EF9F27"];
const SEGMENTS = ["seg1", "seg2", "seg3"]; // replace with actual keys

export default function Chart() {
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={320}>
        <BarChart data={DATA}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip formatter={(v) => v.toLocaleString()} />
          <Legend />
          {SEGMENTS.map((s, i) => (
            <Bar key={s} dataKey={s} name={s} stackId="a" fill={COLORS[i % COLORS.length]}
              radius={i === SEGMENTS.length - 1 ? [4, 4, 0, 0] : [0, 0, 0, 0]} />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## area-trend — Filled area with trend emphasis

```jsx
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

const DATA = [{ period: "2018", value: 1200 }];

export default function Chart() {
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={300}>
        <AreaChart data={DATA}>
          <defs>
            <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#003F6B" stopOpacity={0.15} />
              <stop offset="95%" stopColor="#003F6B" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="period" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip formatter={(v) => v.toLocaleString()} />
          <Area type="monotone" dataKey="value" name="METRIC" stroke="#003F6B" strokeWidth={2} fill="url(#grad)" />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## scatter — Two numeric variables

```jsx
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

const DATA = [{ x: 10, y: 200, label: "2018" }];

export default function Chart() {
  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: "1rem" }}>
      <h2 style={{ fontSize: 16, fontWeight: 500, marginBottom: 16, color: "#003F6B" }}>CHART TITLE</h2>
      <ResponsiveContainer width="100%" height={320}>
        <ScatterChart>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="x" name="X LABEL" tick={{ fontSize: 12 }} />
          <YAxis dataKey="y" name="Y LABEL" tick={{ fontSize: 12 }} tickFormatter={v => v.toLocaleString()} />
          <Tooltip cursor={{ strokeDasharray: "3 3" }} formatter={(v) => v.toLocaleString()} />
          <Scatter data={DATA} fill="#003F6B" fillOpacity={0.7} />
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
```

---

## HTML Report — Chart.js template (for downloadable file)

Use this as the chart block inside the downloadable HTML report. Replace `CHART_DATA` and labels.

```html
<canvas id="mainChart" height="100"></canvas>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<script>
new Chart(document.getElementById('mainChart'), {
  type: 'line', // or 'bar'
  data: {
    labels: ['2018', '2019', '2020', '2021', '2022'],
    datasets: [{
      label: 'METRIC NAME',
      data: [1200, 1350, 1100, 1420, 1380],
      borderColor: '#003F6B',
      backgroundColor: 'rgba(0,63,107,0.08)',
      borderWidth: 2,
      pointRadius: 4,
      tension: 0.3,
      fill: true
    }, {
      label: 'Forecast',
      data: [null, null, null, null, 1380, 1450, 1520],
      borderColor: '#EF4135',
      borderDash: [6, 4],
      borderWidth: 2,
      pointRadius: 3,
      fill: false
    }]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { position: 'bottom' },
      tooltip: { callbacks: { label: ctx => ctx.parsed.y?.toLocaleString() } }
    },
    scales: {
      y: { ticks: { callback: v => v.toLocaleString() } }
    }
  }
});
</script>
```
