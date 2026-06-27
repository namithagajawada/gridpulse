import React, { useState } from "react";
import { ThemeProvider } from "./ThemeContext";
import LandingPage from "./pages/LandingPage";
import Dashboard from "./pages/Dashboard";

export default function App() {
  const [view, setView] = useState("landing"); // "landing" | "dashboard"

  return (
    <ThemeProvider>
      {view === "landing" ? (
        <LandingPage onLaunch={() => setView("dashboard")} />
      ) : (
        <Dashboard onHome={() => setView("landing")} />
      )}
    </ThemeProvider>
  );
}