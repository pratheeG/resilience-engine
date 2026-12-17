import React from 'react';

const AppHeader: React.FC = () => (
  <header className="app-header">
    <div className="header-inner">
      <div className="header-brand">
        <span className="header-logo">⚡</span>
        <div>
          <h1 className="header-title">Resilience Engine</h1>
          <p className="header-subtitle">Spring Boot · MongoDB · LitmusChaos</p>
        </div>
      </div>
      <div className="header-badges">
        <span className="tech-badge spring">Spring Boot 3.2</span>
        <span className="tech-badge mongo">MongoDB</span>
        <span className="tech-badge react">React + TS</span>
        <span className="tech-badge litmus">LitmusChaos</span>
      </div>
    </div>
  </header>
);

export default AppHeader;
