import { useEffect } from "react";

const Cursor = () => {
  useEffect(() => {
    const dot = document.createElement("div");
    const ring = document.createElement("div");

    dot.className = "cursor-dot";
    ring.className = "cursor-ring";

    document.body.appendChild(dot);
    document.body.appendChild(ring);

    let mouseX = 0;
    let mouseY = 0;

    let ringX = 0;
    let ringY = 0;

    const speed = 0.15;

    const move = (e) => {
      mouseX = e.clientX;
      mouseY = e.clientY;

      // ✅ PERFECT OFFSET + CENTER FIX
      const offsetX = 10;
      const offsetY = -6;

      dot.style.left = mouseX + offsetX + "px";
      dot.style.top = mouseY + offsetY + "px";
    };

    const animate = () => {
      ringX += (mouseX - ringX) * speed;
      ringY += (mouseY - ringY) * speed;

      ring.style.left = ringX + "px";
      ring.style.top = ringY + "px";

      requestAnimationFrame(animate);
    };

    document.addEventListener("mousemove", move);
    animate();

    return () => {
      document.removeEventListener("mousemove", move);
    };
  }, []);

  return null;
};

export default Cursor;