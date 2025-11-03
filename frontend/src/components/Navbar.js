import React from "react";
import { useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();

  const handleLogout = async () => {
    await fetch("http://127.0.0.1:8000/accounts/api/logout/", {
      method: "POST",
      credentials: "include",
    });
    navigate("/login");
  };

  return (
    <nav
      style={{
        backgroundColor: "#ffffff",
        padding: "15px 40px",
        boxShadow: "0 2px 5px rgba(0,0,0,0.1)",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        position: "sticky",
        top: 0,
        zIndex: 1000,
      }}
    >
      <h2 style={{ color: "#333", margin: 0 }}>Autoencoder Image Compressor</h2>
      <button onClick={handleLogout} style={{ 
        padding: "8px 16px" ,
        backgroundColor: "#185a9d",
        display: "flex",
        color:"white",
        borderRadius: "8px",
        border: "none",
      }}>
        Logout
      </button>
    </nav>
  );
}

export default Navbar;
