import { useEffect, useState } from "react";

type HealthResponse = { status: string };
function App() {
  const [data, setData] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    fetch("/api/health")
      .then((response: Response) => {
        if (!response.ok) throw new Error(`Error: ${response.status}`);
        else return response.json();
      })
      .then((json: HealthResponse) => {
        setData(json);
      })
      .catch((err) => {
        console.error(err);
        setError(err instanceof Error ? err.message : "Error desconocido");
      });
  }, []);
  if (error) {
    return <div>{error}</div>;
  } else if (data === null) {
    return <div>Cargando</div>;
  }
  return <div>{data?.status}</div>;
}

export default App;
