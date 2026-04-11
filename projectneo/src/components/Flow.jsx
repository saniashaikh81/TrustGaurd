import React from "react";
import "bootstrap-icons/font/bootstrap-icons.css";

const Flow = () => {
  const items = [
    { text: "90%+ Accuracy", icon: "bi-speedometer2" },
    { text: "AI Guidance", icon: "bi-robot" },
    { text: "Fraud Detection", icon: "bi-shield-exclamation" },
    { text: "Verify & Protect", icon: "bi-shield-check" },
  ];

  return (
    <section className="py-20 text-center">

  {/* 🔥 PREMIUM HEADING */}
  <div className="mb-14 flex flex-col items-center">

    <p className="text-xs tracking-[4px] text-cyan-400 mb-2">
      SYSTEM
    </p>

    <h2 className="flow-heading text-3xl md:text-4xl font-bold mb-3">
      CAPABILITIES
    </h2>

    {/* glowing line */}
    <div className="w-24 h-[2px] bg-gradient-to-r from-transparent via-cyan-400 to-transparent blur-[1px]"></div>

  </div>

      {/* CARDS */}
      <div className="flex flex-wrap justify-center gap-8">

        {items.map((item, i) => (
          <div
            key={i}
            className="group w-[180px] p-6 rounded-2xl bg-white/5 backdrop-blur-lg border border-cyan-500/10 transition duration-300 hover:-translate-y-2 hover:shadow-[0_0_25px_rgba(0,212,255,0.2)]"
          >

            {/* ICON CIRCLE */}
            <div className="w-14 h-14 mx-auto flex items-center justify-center rounded-full border border-cyan-400/30 bg-cyan-400/10 text-cyan-400 text-xl mb-4 group-hover:scale-110 transition">
              <i className={`bi ${item.icon}`}></i>
            </div>

            {/* TEXT */}
            <p className="text-sm text-gray-300 group-hover:text-white transition">
              {item.text}
            </p>

          </div>
        ))}

      </div>

    </section>
  );
};

export default Flow;