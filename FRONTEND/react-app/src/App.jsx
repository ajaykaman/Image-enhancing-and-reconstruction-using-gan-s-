import { useState } from "react";

export default function App() {
  const [file, setFile] = useState(null);
  const [uploaded, setUploaded] = useState("");
  const [denoised, setDenoised] = useState("");
  const [reconstructed, setReconstructed] = useState("");
  const [loading, setLoading] = useState(false);

  const upload = async () => {
    if (!file) {
      alert("Please select a file!");
      return;
    }

    setLoading(true);
    setUploaded(URL.createObjectURL(file)); // Show uploaded image immediately
    setDenoised("");
    setReconstructed("");

    const formData = new FormData();
    formData.append("image", file);

    try {
      const res = await fetch("http://localhost:5000/upload", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      // Cache-busting
      setDenoised(data.denoised + "?t=" + Date.now());
      setReconstructed(data.reconstructed + "?t=" + Date.now());

    } catch (err) {
      console.error(err);
      alert("Upload failed. Check backend console.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ textAlign: "center", marginTop: "40px" }}>
      <h2>Image Denoising + Reconstruction</h2>

      <input
        type="file"
        onChange={e => setFile(e.target.files[0])}
      />
      <br /><br />

      <button onClick={upload} disabled={loading}>
        {loading ? "Processing..." : "Upload & Process"}
      </button>

      <br /><br />

      {(uploaded || denoised || reconstructed) && (
        <div style={{ display: "flex", justifyContent: "center", gap: "20px", flexWrap: "wrap" }}>
          {uploaded && (
            <div>
              <h3>Uploaded Image</h3>
              <img
                src={uploaded}
                style={{ width: "300px", border: "2px solid #888" }}
              />
            </div>
          )}
          {denoised && (
            <div>
              <h3>Denoised Output</h3>
              <img
                src={denoised}
                style={{ width: "300px", border: "2px solid #555" }}
              />
            </div>
          )}
          {reconstructed && (
            <div>
              <h3>Reconstructed Output</h3>
              <img
                src={reconstructed}
                style={{ width: "300px", border: "2px solid green" }}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
