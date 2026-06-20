import { Link, Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from './auth/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import { EstimateDetailPage } from './pages/EstimateDetailPage';
import { LoginPage } from './pages/LoginPage';
import { ProductsPage } from './pages/ProductsPage';
import { ProjectDetailPage } from './pages/ProjectDetailPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { RegisterPage } from './pages/RegisterPage';
import { SupplierDetailPage } from './pages/SupplierDetailPage';
import { SuppliersPage } from './pages/SuppliersPage';

function Layout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth();
  return (
    <div>
      <header className="topbar">
        <Link to="/" className="logo">Прайсы и сметы</Link>
        <nav>
          <Link to="/suppliers">Поставщики</Link>
          <Link to="/products">Каталог</Link>
          <Link to="/projects">Проекты</Link>
        </nav>
        <div className="userbox">
          {user ? <span>{user.username}</span> : null}
          <button onClick={logout}>Выйти</button>
        </div>
      </header>
      <main className="container">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/" element={<ProtectedRoute><Layout><Navigate to="/suppliers" /></Layout></ProtectedRoute>} />
      <Route path="/suppliers" element={<ProtectedRoute><Layout><SuppliersPage /></Layout></ProtectedRoute>} />
      <Route path="/suppliers/:id" element={<ProtectedRoute><Layout><SupplierDetailPage /></Layout></ProtectedRoute>} />
      <Route path="/products" element={<ProtectedRoute><Layout><ProductsPage /></Layout></ProtectedRoute>} />
      <Route path="/projects" element={<ProtectedRoute><Layout><ProjectsPage /></Layout></ProtectedRoute>} />
      <Route path="/projects/:id" element={<ProtectedRoute><Layout><ProjectDetailPage /></Layout></ProtectedRoute>} />
      <Route path="/estimates/:id" element={<ProtectedRoute><Layout><EstimateDetailPage /></Layout></ProtectedRoute>} />
    </Routes>
  );
}
