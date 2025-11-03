import React, { useState } from "react";

function Compressor() {
  const [image, setImage] = useState(null);
  const [originalPreview, setOriginalPreview] = useState(null);
  const [compressedUrl, setCompressedUrl] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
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
        // Parse numerical values properly (remove units if Django sends KB/suffix)
        const originalSize = parseFloat(data.original_size);
        const compressedSize = parseFloat(data.compressed_size);
        const time = parseFloat(data.compression_time);

        const sizeReduction = (originalSize - compressedSize).toFixed(2);
        const ratio = (originalSize / compressedSize).toFixed(2);
        const savings = ((1 - compressedSize / originalSize) * 100).toFixed(2);

        setCompressedUrl(data.compressed_image);
        setMetrics({
          original_size: originalSize.toFixed(2),
          compressed_size: compressedSize.toFixed(2),
          size_reduction: sizeReduction,
          ratio,
          savings,
          time: time.toFixed(2),
        });
      } else {
        alert(data.error || "Compression failed");
      }
    } catch (err) {
      console.error("Upload error:", err);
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
    <div style={{ padding: "40px", textAlign: "center", minHeight: "100vh" }}>
      <h2 style={{ marginBottom: "20px", fontWeight: "600" }}>Image Compressor</h2>

      <div style={{ marginBottom: "20px" }}>
        <input
          type="file"
          accept="image/*"
          onChange={handleFileChange}
          style={{
            border: "1px solid #ccc",
            padding: "8px",
            borderRadius: "6px",
            cursor: "pointer",
          }}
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
      </div>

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
                <h4>Original</h4>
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
                <h4>Compressed</h4>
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
                  padding: "10px 25px",
                  borderRadius: "8px",
                  cursor: "pointer",
                }}
              >
                Download Compressed Image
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
                  Size Reduction
                </td>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  {metrics.size_reduction} KB saved
                </td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  Compression Ratio
                </td>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  {metrics.ratio}:1
                </td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px", borderBottom: "1px solid #ddd" }}>
                  Savings Percentage
                </td>
                <td style={{ padding: "10px 16px" }}>{metrics.savings}% reduction</td>
              </tr>
              <tr>
                <td style={{ padding: "10px 16px" }}>Compression Time</td>
                <td style={{ padding: "10px 16px" }}>{metrics.time} s</td>
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Compressor;
