import React from "react";
import "bootstrap-icons/font/bootstrap-icons.css";

const Navbar = () => {

  const scrollToSection = (id) => {
    const section = document.getElementById(id);

    if (section) {
      section.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }
  };

  return (
    <nav className="navbar-glass">

      {/* LOGO */}
      <div className="logo">
        <i className="bi bi-shield-lock-fill"></i>
        <span>TrustGuard</span>
      </div>

      {/* LINKS */}
      <div className="nav-links">

        <span
          className="nav-link-custom"
          onClick={() => scrollToSection("home")}
        >
          Home
        </span>

        <span
          className="nav-link-custom"
          onClick={() => scrollToSection("detect")}
        >
          Detection
        </span>

      </div>

    </nav>
  );
};

export default Navbar;