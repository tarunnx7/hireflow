import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

import LoginPage from "../../features/auth/pages/loginPage";
import DashboardPage from "../../features/dashboard/pages/DashboardPage";
import NotFoundPage from "../pages/NotfoundPage";

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<LoginPage />} />

        {/* Temporary dashboard route */}
        <Route path="/" element={<DashboardPage />} />

        {/* Fallback */}
        <Route path="/404" element={<NotFoundPage />} />
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </BrowserRouter>
  );
}