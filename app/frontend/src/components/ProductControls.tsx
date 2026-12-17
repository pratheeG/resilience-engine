import React from 'react';
import type { ProductCategory } from '../types';

const CATEGORIES: { label: string; value: ProductCategory }[] = [
  { label: 'All', value: 'all' },
  { label: '💻 Electronics', value: 'electronics' },
  { label: '🪑 Furniture', value: 'furniture' },
  { label: '📚 Books', value: 'books' },
];

interface ProductControlsProps {
  search: string;
  category: ProductCategory;
  loading: boolean;
  onSearchChange: (value: string) => void;
  onCategoryChange: (value: ProductCategory) => void;
  onRefresh: () => void;
}

const ProductControls: React.FC<ProductControlsProps> = ({
  search,
  category,
  loading,
  onSearchChange,
  onCategoryChange,
  onRefresh,
}) => (
  <div className="product-controls">
    <div className="search-box">
      <span className="search-icon">🔍</span>
      <input
        type="text"
        placeholder="Search products..."
        value={search}
        onChange={(e) => onSearchChange(e.target.value)}
        className="search-input"
      />
    </div>
    <div className="category-tabs">
      {CATEGORIES.map((cat) => (
        <button
          key={cat.value}
          className={`category-tab ${category === cat.value ? 'active' : ''}`}
          onClick={() => onCategoryChange(cat.value)}
        >
          {cat.label}
        </button>
      ))}
    </div>
    <button className="refresh-btn primary" onClick={onRefresh} disabled={loading}>
      {loading ? '⟳ Loading...' : '↺ Refresh'}
    </button>
  </div>
);

export default ProductControls;
