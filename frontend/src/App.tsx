import { BrowserRouter, Routes, Route } from "react-router-dom";
import { ThemeProvider } from "./hooks/useTheme";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Analyze from "./pages/Analyze";
import History from "./pages/History";
import Techniques from "./pages/Techniques";
import HowItWorks from "./pages/HowItWorks";
import DemoMode from "./pages/DemoMode";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Dashboard />} />
            <Route path="analyze" element={<Analyze />} />
            <Route path="history" element={<History />} />
            <Route path="techniques" element={<Techniques />} />
            <Route path="how-it-works" element={<HowItWorks />} />
            <Route path="demo" element={<DemoMode />} />
            <Route path="settings" element={<Settings />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}
