// src/components/Sidebar.tsx
import React from "react";
import { NavLink } from "react-router-dom";
import { HomeIcon, Cog6ToothIcon } from "@heroicons/react/24/outline";

const Sidebar: React.FC = () => {
  const linkClass = "flex items-center p-2 rounded hover:bg-gray-200 dark:hover:bg-gray-700";
  const activeClass = "bg-gray-300 dark:bg-gray-600";

  return (
    <nav className="w-64 h-screen bg-gray-100 dark:bg-gray-800 p-4 flex flex-col">
      <h2 className="text-lg font-semibold mb-4 text-gray-800 dark:text-gray-200">Menu</h2>
      <NavLink
        to="/"
        className={({ isActive }) => `${linkClass} ${isActive ? activeClass : ""}`}
      >
        <HomeIcon className="h-5 w-5 mr-2 text-gray-600 dark:text-gray-300" />
        Dashboard
      </NavLink>
      <NavLink
        to="/settings"
        className={({ isActive }) => `${linkClass} ${isActive ? activeClass : ""}`}
      >
        <Cog6ToothIcon className="h-5 w-5 mr-2 text-gray-600 dark:text-gray-300" />
        Settings
      </NavLink>
    </nav>
  );
};

export default Sidebar;
