import { Link, Navigate, Outlet, Route, Routes, useNavigate } from "react-router-dom";
import { isLoggedIn, logout } from "./api";
import Consent from "./pages/Consent";
import History from "./pages/History";
import Login from "./pages/Login";
import Result from "./pages/Result";
import Upload from "./pages/Upload";

function Private() {
  const navigate = useNavigate();
  if (!isLoggedIn()) return <Navigate to="/login" replace />;
  return (
    <>
      <header>
        <b>CariesScan</b>
        <nav>
          <Link to="/upload">New</Link>
          <Link to="/history">History</Link>
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
          >
            Exit
          </button>
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Private />}>
        <Route path="/consent" element={<Consent />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/history" element={<History />} />
        <Route path="/analyses/:id" element={<Result />} />
      </Route>
      <Route path="*" element={<Navigate to="/upload" replace />} />
    </Routes>
  );
}
