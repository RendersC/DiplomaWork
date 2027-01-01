import { Navigate, NavLink, Outlet, Route, Routes, useNavigate } from "react-router-dom";
import { isLoggedIn, logout } from "./api";
import Icon from "./Icon";
import Account from "./pages/Account";
import Consent from "./pages/Consent";
import History from "./pages/History";
import Login from "./pages/Login";
import Result from "./pages/Result";
import Upload from "./pages/Upload";
import Toast from "./Toast";

function Private() {
  const navigate = useNavigate();
  if (!isLoggedIn()) return <Navigate to="/login" replace />;
  return (
    <div className="shell">
      <header className="rail">
        <span className="brand"><Icon name="scan" />CariesScan</span>
        <nav>
          <NavLink to="/upload"><Icon name="plus" />New</NavLink>
          <NavLink to="/history"><Icon name="clock" />History</NavLink>
          <NavLink to="/account"><Icon name="user" />Account</NavLink>
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
          >
            <Icon name="exit" />Exit
          </button>
        </nav>
      </header>
      <main>
        <Outlet />
      </main>
      <Toast />
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Private />}>
        <Route path="/consent" element={<Consent />} />
        <Route path="/account" element={<Account />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/history" element={<History />} />
        <Route path="/analyses/:id" element={<Result />} />
      </Route>
      <Route path="*" element={<Navigate to="/upload" replace />} />
    </Routes>
  );
}
