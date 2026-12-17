import React, { useState } from 'react';
import { useProducts } from '../hooks/useProducts';
import type { Product } from '../types';
import ProductCard from './ProductCard';
import ProductControls from './ProductControls';

interface ProductGridProps {
  loading: boolean;
  error: string | null;
  items: Product[];
  onRetry: () => void;
  onDelete: (id: string) => void;
}

const ProductContent: React.FC<ProductGridProps> = ({ loading, error, items, onRetry, onDelete }) => {
  if (loading) {
    return (
      <div className="skeleton-grid">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="skeleton-card" />
        ))}
      </div>
    );
  }
  if (error) {
    return (
      <div className="error-state">
        <span className="error-icon">⚠️</span>
        <p>{error}</p>
        <button className="refresh-btn primary" onClick={onRetry}>Retry</button>
      </div>
    );
  }
  if (items.length === 0) {
    return (
      <div className="empty-state">
        <span className="empty-icon">📭</span>
        <p>No products found.</p>
      </div>
    );
  }
  return (
    <div className="product-grid">
      {items.map((product) => (
        <ProductCard key={product.id} product={product} onDelete={onDelete} />
      ))}
    </div>
  );
};

const ProductList: React.FC = () => {
  const { products, loading, error, category, setCategory, loadProducts, handleDelete } = useProducts();
  const [search, setSearch] = useState<string>('');
  const term = search.toLowerCase();
  const filtered = products.filter(
    (p) => p.name.toLowerCase().includes(term) || p.description?.toLowerCase().includes(term)
  );

  return (
    <section className="product-section">
      <ProductControls
        search={search}
        category={category}
        loading={loading}
        onSearchChange={setSearch}
        onCategoryChange={setCategory}
        onRefresh={() => void loadProducts()}
      />
      <div className="results-summary">
        {!loading && !error && (
          <span>
            Showing <strong>{filtered.length}</strong> of <strong>{products.length}</strong> products
          </span>
        )}
      </div>
      <ProductContent
        loading={loading}
        error={error}
        items={filtered}
        onRetry={() => void loadProducts()}
        onDelete={(id) => void handleDelete(id)}
      />
    </section>
  );
};

export default ProductList;
