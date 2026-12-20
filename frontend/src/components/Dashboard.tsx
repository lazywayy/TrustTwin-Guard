// src/components/Dashboard.tsx
import React, { useEffect, useState } from 'react';
import SensorCharts from './SensorCharts';

interface TelemetryMessage {
  timestamp: string;
  temperature?: number;
  current?: number;
  vibration?: number;
  trusted?: boolean;
}

const Dashboard: React.FC = () => {
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState<TelemetryMessage[]>([]);

  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8000/ws/telemetry');
    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as TelemetryMessage;
        setMessages((prev) => [...prev.slice(-19), data]); // keep last 20
      } catch (e) {
        console.error('Invalid WS payload', e);
      }
    };
    return () => ws.close();
  }, []);

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">TrustTwin‑Guard Dashboard</h1>
      <p className="mb-2">
        Connection status:{' '}
        <span className={connected ? 'text-green-600' : 'text-red-600'}>
          {connected ? 'Connected' : 'Disconnected'}
        </span>
      </p>
      {/* Charts */}
      <SensorCharts data={messages} />
      {/* Recent raw messages */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
        {messages.map((msg, idx) => (
          <div key={idx} className="border p-3 rounded shadow-sm bg-white">
            <div className="text-sm text-gray-500">{msg.timestamp}</div>
            <div className="mt-1">
              <strong>Temp:</strong> {msg.temperature ?? '--'} °C
            </div>
            <div>
              <strong>Current:</strong> {msg.current ?? '--'} A
            </div>
            <div>
              <strong>Vibration:</strong> {msg.vibration ?? '--'}
            </div>
            <div>
              <strong>Trusted:</strong>{' '}
              {msg.trusted ? (
                <span className="text-green-600">Yes</span>
              ) : (
                <span className="text-red-600">No</span>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Dashboard;

