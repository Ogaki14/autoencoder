import React, { useState } from "react";

function Compressor() {
  const [image, setImage] = useState(null);
  const [originalPreview, setOriginalPreview] = useState(null);
  const [compressedUrl, setCompressedUrl] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    setImage(file);
    setOriginalPreview(URL.createObjectURL(file));
    setCompressedUrl(null);
    setMetrics(null);
  };

  const handleUpload = async () => {
    if (!image) {
      alert("Please select an image first");
      return;
    }

    const formData = new FormData();
    formData.append("image", image);

    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/compressor/api/compress/", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (response.ok) {
        setCompressedUrl(data.compressed_image);
        setMetrics({
          original_size: data.original_size,
          compressed_size: data.compressed_size,
          ratio: data.compression_ratio,
          time: data.compression_time,
        });
      } else {
        alert(data.error || "Compression failed");
      }
    } catch {
      alert("Error connecting to the backend. Make sure Django is running.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!compressedUrl) return;
    const link = document.createElement("a");
    link.href = `http://127.0.0.1:8000${compressedUrl}`;
    link.download = compressedUrl.split("/").pop();
    link.click();
  };

  return (
    <div style={{ padding: "40px", textAlign: "center" }}>
      <h2 style={{ marginBottom: "20px", fontWeight: "600" }}>Image Compressor</h2>

      <input
        type="file"
        accept="image/*"
        onChange={handleFileChange}
        style={{ marginBottom: "15px" }}
      />
      <button
        onClick={handleUpload}
        disabled={loading}
        style={{
          backgroundColor: "#007BFF",
          color: "white",
          border: "none",
          padding: "10px 20px",
          borderRadius: "8px",
          marginLeft: "10px",
          cursor: loading ? "not-allowed" : "pointer",
        }}
      >
        {loading ? "Compressing..." : "Compress"}
      </button>

      {(originalPreview || compressedUrl) && (
        <>
          <div
            style={{
              display: "flex",
              justifyContent: "center",
              alignItems: "flex-start",
              marginTop: "40px",
              gap: "60px",
              flexWrap: "wrap",
            }}
          >
            {originalPreview && (
              <div style={{ textAlign: "center" }}>
                <h4 style={{ marginBottom: "10px" }}>Original</h4>
                <img
                  src={originalPreview}
                  alt="Original"
                  style={{
                    width: "320px",
                    height: "320px",
                    objectFit: "cover",
                    borderRadius: "12px",
                    border: "2px solid #ddd",
                  }}
                />
              </div>
            )}

            {compressedUrl && (
              <div style={{ textAlign: "center" }}>
                <h4 style={{ marginBottom: "10px" }}>Compressed</h4>
                <img
                  src={`http://127.0.0.1:8000${compressedUrl}`}
                  alt="Compressed"
                  style={{
                    width: "320px",
                    height: "320px",
                    objectFit: "cover",
                    borderRadius: "12px",
                    border: "2px solid #ddd",
                  }}
                />
              </div>
            )}
          </div>

          {compressedUrl && (
            <div style={{ marginTop: "25px" }}>
              <button
                onClick={handleDownload}
                style={{
                  backgroundColor: "#28a745",
                  color: "white",
                  border: "none",
                  padding: "10px 22px",
                  borderRadius: "8px",
                  cursor: "pointer",
                  fontSize: "16px",
                }}
              >
                Download Image
              </button>
            </div>
          )}
        </>
      )}

      {metrics && (
        <div
          style={{
            marginTop: "50px",
            display: "flex",
            justifyContent: "center",
          }}
        >
          <table
            style={{
              borderCollapse: "collapse",
              width: "80%",
              maxWidth: "600px",
              textAlign: "left",
              backgroundColor: "#f8f9fa",
              borderRadius: "12px",
              overflow: "hidden",
              boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
            }}
          >
            <thead style={{ backgroundColor: "#007BFF", color: "white" }}>
              <tr>
                <th style={{ padding: "12px 16px" }}>Metric</th>
                <th style={{ padding: "12px 16px" }}>Value</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  Original Size
                </td>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  {metrics.original_size} KB
                </td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  Compressed Size
                </td>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  {metrics.compressed_size} KB
                </td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  Compression Ratio
                </td>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  {metrics.ratio}%
                </td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px" }}>Compression Time</td>
                <td style={{ padding: "10px 16px" }}>{metrics.time} seconds</td>
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Compressor;
