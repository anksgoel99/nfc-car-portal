import React, { useState } from "react";
import axios from "axios";

function App() {
  const [count, setCount] = useState(10);
  const [loading, setLoading] = useState(false);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const response = await axios.post(
        `http://localhost:8000/admin/qr/generate-zip?count=${count}`,
        {},
        { responseType: "blob" }
      );
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "labeled_qr_codes.zip");
      document.body.appendChild(link);
      link.click();
    } catch (error) {
      alert("Error generating QR ZIP");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: "2rem", fontFamily: "Arial" }}>
      <h2>QR Code ZIP Generator</h2>
      <label>
        Number of QR Codes:{" "}
        <input
          type="number"
          value={count}
          onChange={(e) => setCount(e.target.value)}
          min="1"
        />
      </label>
      <br />
      <button onClick={handleGenerate} disabled={loading} style={{ marginTop: "1rem" }}>
        {loading ? "Generating..." : "Download ZIP"}
      </button>
    </div>
  );
}

export default App;