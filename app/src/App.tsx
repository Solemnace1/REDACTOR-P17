import { lazy, Suspense } from "react";
import { HashRouter, Route, Routes } from "react-router-dom";
import { Marco } from "@/componentes/Marco";
import { Cargando, Mensaje } from "@/componentes/ui";
import { useDatos } from "@/datos/proveedor";
import Inicio from "@/paginas/Inicio";
import Nuevo from "@/paginas/Nuevo";
import Acuerdo, { CorregirRespuestas } from "@/paginas/Acuerdo";

const Jueces = lazy(() => import("@/paginas/Jueces"));
const Ajustes = lazy(() => import("@/paginas/Ajustes"));
const Machotes = lazy(() => import("@/paginas/Machotes"));
const Bitacora = lazy(() => import("@/paginas/Bitacora"));

export function Rutas() {
  const { repo, error } = useDatos();
  if (error) return <div className="p-10"><Mensaje tipo="error" titulo="No se pudo abrir">{error}</Mensaje></div>;
  if (!repo) return <Cargando texto="Abriendo tus acuerdos…" />;
  return <Marco>
    <Suspense fallback={<Cargando />}>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/nuevo" element={<Nuevo />} />
        <Route path="/nuevo/:id" element={<Nuevo />} />
        <Route path="/acuerdo/:id" element={<Acuerdo />} />
        <Route path="/acuerdo/:id/respuestas" element={<CorregirRespuestas />} />
        <Route path="/jueces" element={<Jueces />} />
        <Route path="/ajustes" element={<Ajustes />} />
        <Route path="/machotes" element={<Machotes />} />
        <Route path="/bitacora" element={<Bitacora />} />
        <Route path="*" element={<Mensaje tipo="aviso">Esa página no existe.</Mensaje>} />
      </Routes>
    </Suspense>
  </Marco>;
}

export default function App() {
  return <HashRouter><Rutas /></HashRouter>;
}
