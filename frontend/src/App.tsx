import { useEffect, useState } from "react";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [status, setStatus] = useState("Comprobando...");

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => response.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("Sin conexión con la API."));
  }, []);

  return <h1>Study Assistant: API {status}</h1>
}

export default App;