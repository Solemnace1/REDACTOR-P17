import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { ProveedorDatos } from "./datos/proveedor";
import "./estilos.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode><ProveedorDatos><App /></ProveedorDatos></StrictMode>,
);
