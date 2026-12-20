// src/components/Header.tsx
import React, { useEffect, useState } from "react";
import { MoonIcon, SunIcon } from "@heroicons/react/24/outline";

const Header: React.FC = () => {
  const [dark, setDark] = useState(() => {
    // Read from localStorage or default to system preference
    if (typeof window !== "undefined") {
      const saved = localStorage.getItem("theme");
      if (saved) return saved === "dark";
      return window.matchMedia("(prefers-color-scheme: dark)").matches;
    }
    return false;
  });

  useEffect(() => {
    const root = document.documentElement;
    if (dark) {
      root.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      root.classList.remove("dark");
      localStorage.setItem("theme", "light");
    }
  }, [dark]);

  return (
    <header className="flex items-center justify-between bg-white dark:bg-gray-800 p-4 shadow">
      <h1 className="text-xl font-semibold text-gray-800 dark:text-gray-200">TrustTwin‑Guard</h1>
      <button
        onClick={() => setDark(!dark)}
        className="p-2 rounded hover:bg-gray-200 dark:hover:bg-gray-700"
        aria-label="Toggle dark mode"
      >
        {dark ? <SunIcon className="h-6 w-6 text-yellow-400" /> : <MoonIcon className="h-6 w-6 text-gray-600" />}
      </button>
    </header>
  );
};

export default Header;
