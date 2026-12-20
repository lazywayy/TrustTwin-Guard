// src/components/Settings.tsx
import React from "react";
import { ToastContainer, toast } from "react-toastify";

const Settings: React.FC = () => {
  const handleSave = () => {
    toast.success("Policy saved (demo)");
  };

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold mb-4">Safety Policy Editor</h2>
      <p className="mb-2 text-gray-600 dark:text-gray-300">
        Paste your JSON/YAML policy below. (In a full implementation this would be loaded from the backend.)
      </p>
      <textarea
  className="w-full h-64 p-2 border rounded bg-white dark:bg-gray-700 dark:text-gray-200"
  defaultValue={`{
  "max_motor_speed": 3000,
  "allowed_actions": ["START_MOTOR", "STOP_MOTOR"]
}`}
/>
      <button
        onClick={handleSave}
        className="mt-4 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
      >
        Save Policy
      </button>
      <ToastContainer position="top-right" autoClose={3000} />
    </div>
  );
};

export default Settings;
