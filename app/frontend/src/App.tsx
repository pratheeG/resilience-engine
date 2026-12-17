import React from 'react';
import { Toaster } from 'react-hot-toast';
import AppHeader from './components/AppHeader';
import ChaosStatus from './components/ChaosStatus';
import ProductList from './components/ProductList';
import './index.css';

const App: React.FC = () => (
  <div className="app">
    <Toaster position="top-right" toastOptions={{ duration: 3000 }} />
    <AppHeader />
    <main className="app-main">
      <section className="app-section">
        <h2 className="section-title">
          <span className="section-icon">🩺</span> Service Health
        </h2>
        <ChaosStatus />
      </section>
      <div className="section-divider" />
      <section className="app-section">
        <h2 className="section-title">
          <span className="section-icon">🛍️</span> Product Catalog
          <span className="section-subtitle">— Target service for chaos experiments</span>
        </h2>
        <ProductList />
      </section>
    </main>
    <footer className="app-footer">
      <p>
        Built for LitmusChaos experiments · Endpoints: <code>/api/products</code> ·{' '}
        <code>/actuator/health</code> · <code>/actuator/metrics</code>
      </p>
    </footer>
  </div>
);

export default App;
