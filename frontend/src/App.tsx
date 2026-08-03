import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import CustomerComplaint from './pages/CustomerComplaint';
import ComplaintHistory from './pages/ComplaintHistory';
import Settings from './pages/Settings';
import ToastContainer from './components/ToastContainer';

function App() {
  return (
    <>
      <ToastContainer />
      <Layout>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/complaint/:id" element={<CustomerComplaint />} />
          <Route path="/history" element={<ComplaintHistory />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </Layout>
    </>
  );
}

export default App;
