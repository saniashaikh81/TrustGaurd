import React from "react";
import LiquidEther from "./LiquidEther";
import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import Flow from "./components/Flow";
import Detection from "./components/Detection";
import Cursor from "./components/cursor";

const App = () => {
  return (
    <div className="relative w-full min-h-screen bg-[#020617] text-white overflow-x-hidden">

      {/* 🔥 Cursor */}
      <Cursor />

      {/* 🔥 FULL PAGE BACKGROUND (ONLY ONCE) */}
      <div className="fixed top-0 left-0 w-full h-screen z-0">
        <LiquidEther
          colors={["#5227FF", "#FF9FFC", "#00d4ff"]}
          mouseForce={20}
          cursorSize={100}
          isViscous
          viscous={30}
          iterationsViscous={32}
          iterationsPoisson={32}
          resolution={0.5}
          isBounce={false}
          autoDemo
          autoSpeed={0.5}
          autoIntensity={2.2}
        />
      </div>

      {/* 🔥 CONTENT */}
      <div className="relative z-10">

        <Navbar />

        {/* HERO FULL SCREEN */}
        <Hero />

        {/* REST SCROLL */}
        <Flow />
        <Detection />

      </div>

    </div>
  );
};

export default App;