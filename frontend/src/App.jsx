import { BrowserRouter, Route, Routes } from "react-router-dom";

import Home from "./pages/Home";
import Demo from "./pages/Demo";
import Run from "./pages/Run";

export default function App() {
  return (
    <BrowserRouter basename="/water-quality-platform">
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/demo" element={<Demo />} />
        <Route path="/run" element={<Run />} />
      </Routes>
    </BrowserRouter>
  );
}
