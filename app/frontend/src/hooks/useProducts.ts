import { useCallback, useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { deleteProduct, fetchAllProducts } from '../services/api';
import type { Product, ProductCategory } from '../types';

export function useProducts() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [category, setCategory] = useState<ProductCategory>('all');

  const loadProducts = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetchAllProducts(category !== 'all' ? category : undefined);
      setProducts(response.data ?? []);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load products';
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, [category]);

  useEffect(() => {
    void loadProducts();
  }, [loadProducts]);

  const handleDelete = useCallback(async (id: string) => {
    try {
      await deleteProduct(id);
      toast.success('Product deleted successfully');
      setProducts((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : 'Failed to delete product');
    }
  }, []);

  return { products, loading, error, category, setCategory, loadProducts, handleDelete };
}
