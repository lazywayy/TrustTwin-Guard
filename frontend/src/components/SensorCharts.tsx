// src/components/SensorCharts.tsx
import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

interface TelemetryMessage {
  timestamp: string;
  temperature?: number;
  current?: number;
  vibration?: number;
}

interface Props {
  data: TelemetryMessage[];
}

const SensorCharts: React.FC<Props> = ({ data }) => {
  // Convert timestamps to a readable format if needed
  const formatted = data.map((d) => ({
    ...d,
    time: new Date(d.timestamp).toLocaleTimeString(),
  }));

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis domain={[0, "auto"]} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="temperature" stroke="#EF4444" name="Temp (°C)" dot={false} />
        </LineChart>
      </ResponsiveContainer>

      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis domain={[0, "auto"]} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="current" stroke="#3B82F6" name="Current (A)" dot={false} />
        </LineChart>
      </ResponsiveContainer>

      <ResponsiveContainer width="100%" height={250}>
        <LineChart data={formatted}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis domain={[0, "auto"]} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="vibration" stroke="#10B981" name="Vibration" dot={false} />
        </LineChart>
        </ResponsiveContainer>
    </div>
  );
};

export default SensorCharts;
