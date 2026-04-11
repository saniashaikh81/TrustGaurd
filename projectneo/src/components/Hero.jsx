import React, { useEffect, useState } from "react";

const slides = [
  {
    title: "Smart AI Protection",
    text: "Detect scams instantly. Analyze threats intelligently.",
  },
  {
    title: "AI Detection Engine",
    text: "Scan URLs, audio & media using ML models.",
  },
  {
    title: "Your Digital Safety",
    text: "Protect your identity & verify content.",
  },
];

const Hero = () => {
  const [index, setIndex] = useState(0);
  const [displayText, setDisplayText] = useState("");
  const [showCursor, setShowCursor] = useState(true);

  useEffect(() => {
    let i = 0;
    const text = slides[index].title;

    setDisplayText("");
    setShowCursor(true);

    const typing = setInterval(() => {
      setDisplayText(text.slice(0, i));
      i++;
      if (i > text.length) {
        clearInterval(typing);

        setTimeout(() => {
          setShowCursor(false);
        }, 800);
      }
    }, 45);

    const slideInterval = setInterval(() => {
      setIndex((prev) => (prev + 1) % slides.length);
    }, 5000);

    return () => {
      clearInterval(typing);
      clearInterval(slideInterval);
    };
  }, [index]);

  // 🔥 yellow highlight
  const highlightText = (text) => {
    return text.split(" ").map((word, i) => {
      if (
        word.toLowerCase().includes("detect") ||
        word.toLowerCase().includes("analyze") ||
        word.toLowerCase().includes("protect")
      ) {
        return (
          <span key={i} className="highlight-word mr-1">
            {word}
          </span>
        );
      }
      return <span key={i} className="mr-1">{word}</span>;
    });
  };

  // 🔥 SCROLL FUNCTION
  const handleScroll = () => {
    const section = document.getElementById("detect");
    if (section) {
      section.scrollIntoView({ behavior: "smooth" });
    }
  };

  return (
    <section id = "home"className="h-screen flex flex-col justify-center items-center text-center px-4">

      {/* TITLE */}
      <h1 className="hero-title text-5xl md:text-7xl font-bold mb-6">
        {displayText}
        {showCursor && <span className="typing-cursor">|</span>}
      </h1>

      {/* SUBTEXT */}
      <p className="text-gray-300 text-lg md:text-xl max-w-2xl leading-relaxed">
        {highlightText(slides[index].text)}
      </p>

      {/* BUTTON */}
      <button
        onClick={handleScroll}
        className="mt-8 px-8 py-3 text-lg rounded-full bg-gradient-to-r from-blue-500 to-cyan-400 shadow-lg shadow-cyan-500/30 hover:scale-105 hover:shadow-cyan-400/50 transition duration-300"
      >
        Get Started
      </button>

    </section>
  );
};

export default Hero;